"""Construye un repositorio Kodi estático a partir de paquetes ZIP instalables."""

from gzip import decompress
from hashlib import sha256
from html import escape
import os
from pathlib import Path, PurePosixPath
import re
import shutil
from urllib.parse import urlsplit
from urllib.request import urlopen
import xml.etree.ElementTree as ET
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile

REPOSITORY_ID = "repository.kodi.cristian"
REPOSITORY_NAME = "Barroso616 Repository"
VERSION_PATTERN = r"[0-9][A-Za-z0-9.+~_-]*"


def read_sources():
    configuration = ET.parse("fuentes.xml").getroot()
    version = configuration.get("version", "")
    if configuration.tag != "fuentes" or not re.fullmatch(VERSION_PATTERN, version):
        raise ValueError("el elemento raíz <fuentes> debe tener un atributo version válido")
    directories = list(configuration)
    for directory in directories:
        if directory.tag != "dir":
            raise ValueError("copia cada bloque <dir> directamente dentro de <fuentes>")
        for tag in ("info", "datadir", "checksum"):
            value = (directory.findtext(tag) or "").strip()
            url = urlsplit(value)
            if url.scheme != "https" or not url.hostname or url.username or url.password:
                raise ValueError(f"la fuente {tag} debe usar una URL HTTPS: {value!r}")
            directory.find(tag).text = value
    return version, directories


def publish_filtered_indexes(site, base_url, directories):
    used_names = set()
    for directory in directories:
        catalog_name = directory.attrib.pop("catalogo", None)
        if catalog_name is None:
            continue
        if (not re.fullmatch(r"[a-z0-9-]+", catalog_name) or catalog_name in used_names):
            raise ValueError(f"nombre de catálogo repetido o inválido: {catalog_name!r}")
        used_names.add(catalog_name)
        wanted = {node.get("id", "") for node in directory.findall("incluir")}
        if not wanted or "" in wanted:
            raise ValueError(f"{catalog_name}: indica al menos un ID en <incluir>")

        info = directory.find("info")
        with urlopen(info.text, timeout=25) as upstream:
            original = upstream.read()
        if original.startswith(bytes([0x1F, 0x8B])):
            original = decompress(original)
        available = ET.fromstring(original)
        if available.tag != "addons":
            raise ValueError(f"{catalog_name}: el índice remoto no contiene <addons>")

        filtered = ET.Element("addons")
        filtered.extend(entry for entry in available.findall("addon") if entry.get("id") in wanted)
        missing = wanted - {entry.get("id") for entry in filtered}
        if missing:
            raise ValueError(f"{catalog_name}: faltan complementos en origen: {', '.join(sorted(missing))}")

        ET.indent(filtered)
        manifest = ET.tostring(filtered, encoding="utf-8", xml_declaration=True)
        relative_path = f"catalogos/{catalog_name}"
        target = site / relative_path
        target.mkdir(parents=True)
        (target / "addons.xml").write_bytes(manifest)
        (target / "checksum.txt").write_text(sha256(manifest).hexdigest() + "\n", encoding="ascii")
        info.text = f"{base_url}/{relative_path}/addons.xml"
        info.set("compressed", "false")
        checksum = directory.find("checksum")
        checksum.text = f"{base_url}/{relative_path}/checksum.txt"
        checksum.set("verify", "sha256")
        for item in directory.findall("incluir"):
            directory.remove(item)
        print(f"{catalog_name}: {', '.join(sorted(wanted))}")


def read_addon(package):
    manifests = [
        name for name in package.namelist()
        if re.fullmatch(r"[A-Za-z0-9_.-]+/addon\.xml", name)
    ]
    if len(manifests) != 1:
        raise ValueError("el ZIP debe contener exactamente una carpeta con addon.xml")
    manifest = manifests[0]
    addon = ET.fromstring(package.read(manifest))
    addon_id = addon.get("id", "")
    version = addon.get("version", "")
    if (
        addon.tag != "addon"
        or not re.fullmatch(r"[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)+", addon_id)
        or manifest != f"{addon_id}/addon.xml"
    ):
        raise ValueError("la carpeta interna debe coincidir con el ID de addon.xml")
    if not re.fullmatch(VERSION_PATTERN, version):
        raise ValueError(f"versión no válida: {version!r}")
    return addon, addon_id, version


def publish_package(archive, catalog, package_dir, included):
    with ZipFile(archive) as package:
        addon, addon_id, version = read_addon(package)
        if addon_id == REPOSITORY_ID or addon_id in included:
            raise ValueError(f"ID repetido o reservado: {addon_id}")

        destination = package_dir / addon_id
        destination.mkdir()
        shutil.copyfile(archive, destination / f"{addon_id}-{version}.zip")

        metadata_assets = addon.findall(
            "./extension[@point='xbmc.addon.metadata']/assets/*"
        )
        assets = ["icon.png", "fanart.jpg", f"changelog-{version}.txt"]
        assets.extend(item.text.strip() for item in metadata_assets if item.text)
        for asset in dict.fromkeys(assets):
            path = PurePosixPath(asset)
            if (
                path.is_absolute() or not path.parts or ".." in path.parts
                or "\\" in asset or any(part.startswith(".") for part in path.parts)
            ):
                continue
            member = f"{addon_id}/{path}"
            if member in package.namelist() and not package.getinfo(member).is_dir():
                target = destination.joinpath(*path.parts)
                if target.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".txt"}:
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                with package.open(member) as source, target.open("wb") as output:
                    shutil.copyfileobj(source, output)

        included.add(addon_id)
        catalog.append(addon)
        print(f"Incluido: {addon_id} {version}")


def write_installer(site, base_url, version, external_directories, has_local_packages):
    addon = ET.Element("addon", {
        "id": REPOSITORY_ID,
        "name": REPOSITORY_NAME,
        "version": version,
        "provider-name": "Cristian",
    })
    repository = ET.SubElement(addon, "extension", {"point": "xbmc.addon.repository"})
    if has_local_packages:
        directory = ET.SubElement(repository, "dir")
        for tag, value in {
            "info": f"{base_url}/addons.xml",
            "checksum": f"{base_url}/addons.xml.sha256",
            "datadir": f"{base_url}/repo/",
            "hashes": "false",
        }.items():
            ET.SubElement(directory, tag).text = value
    repository.extend(external_directories)

    metadata = ET.SubElement(addon, "extension", {"point": "xbmc.addon.metadata"})
    ET.SubElement(metadata, "summary", {"lang": "es_ES"}).text = "Repositorio personal de Kodi"
    ET.SubElement(metadata, "platform").text = "all"

    assets = ET.SubElement(metadata, "assets")
    ET.SubElement(assets, "icon").text = "icon.png"

    filename = f"{REPOSITORY_ID}-{version}.zip"
    with ZipFile(site / filename, "w", ZIP_DEFLATED) as installer:
        installer.writestr(
            f"{REPOSITORY_ID}/addon.xml",
            ET.tostring(addon, encoding="utf-8", xml_declaration=True),
        )
        installer.write("icon.png", f"{REPOSITORY_ID}/icon.png")
    (site / "index.html").write_text(
        '<!doctype html>\n<html lang="es"><meta charset="utf-8">\n'
        f"<title>{escape(REPOSITORY_NAME)}</title><h1>{escape(REPOSITORY_NAME)}</h1>\n"
        f'<a href="{escape(filename)}">{escape(filename)}</a>\n</html>\n',
        encoding="utf-8",
    )


def main():
    base_url = os.environ.get("PAGES_URL", "").rstrip("/")
    url = urlsplit(base_url)
    if url.scheme != "https" or not url.hostname or url.query or url.fragment:
        raise SystemExit("Configura GitHub Pages antes de ejecutar la publicación.")

    try:
        version, external_directories = read_sources()
    except (OSError, ET.ParseError, ValueError) as error:
        raise SystemExit(f"fuentes.xml: {error}") from error

    site = Path("_site")
    # El directorio de salida se crea en un checkout limpio de GitHub Actions.
    site.mkdir()
    package_dir = site / "repo"
    package_dir.mkdir()
    catalog = ET.Element("addons")
    included = set()
    for archive in sorted(Path("paquetes").glob("*")):
        if not archive.is_file() or archive.suffix.lower() != ".zip":
            continue
        try:
            publish_package(archive, catalog, package_dir, included)
        except (BadZipFile, ET.ParseError, OSError, ValueError) as error:
            raise SystemExit(f"{archive.name}: {error}") from error

    ET.indent(catalog)
    manifest = ET.tostring(catalog, encoding="utf-8", xml_declaration=True)
    (site / "addons.xml").write_bytes(manifest)
    (site / "addons.xml.sha256").write_text(sha256(manifest).hexdigest(), encoding="ascii")
    if not included and not external_directories:
        raise SystemExit("Añade al menos una fuente o un paquete antes de publicar.")
    try:
        publish_filtered_indexes(site, base_url, external_directories)
    except (OSError, ET.ParseError, ValueError) as error:
        raise SystemExit(f"No se pudo preparar el catálogo filtrado: {error}") from error
    write_installer(site, base_url, version, external_directories, bool(included))


if __name__ == "__main__":
    main()
