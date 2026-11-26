# Barroso616 Repository

Repositorio personal de complementos y skins para Kodi 21 Omega.

Sirve para poder reinstalar Kodi tantas veces como se necesite y recuperar, desde un único repositorio, los complementos que uso habitualmente o que quiero tener a mano. Así tengo centralizadas las fuentes, las skins y las herramientas que considero útiles para montar una instalación desde cero.

## Instalación

1. Descarga el ZIP más reciente desde [Barroso616 Repository](https://barroso616.github.io/kodi/).
2. En Kodi, ve a **Add-ons → Instalar desde un archivo ZIP** y selecciona el archivo descargado.
3. Entra en **Instalar desde repositorio → Barroso616 Repository** y elige los complementos que quieras instalar.

## Catálogo de repositorios

### Jacktook · Sam-Max

Complementos para buscar y reproducir contenido desde distintas fuentes.

- **Jacktook** reúne en Kodi la búsqueda, los catálogos de complementos compatibles de Stremio y la reproducción mediante los servicios o motores que hayas configurado.
- **Jacktook Burst** añade proveedores de búsqueda a Jacktook. **JackTorr** es un motor opcional de reproducción P2P que utiliza TorrServer.

[Repositorio de Sam-Max](https://github.com/Sam-Max/repository.jacktook)

### jurialmunkey

Skins de la familia Arctic y módulos para configurar la portada y explorar catálogos.

- **Arctic Fuse 3** permite organizar la portada en secciones como Películas y Series, con submenús, destacados y widgets configurables. El catálogo también incluye **Arctic Fuse 2** y **Arctic Horizon 2**.
- **TMDb Helper** permite explorar fichas y catálogos de películas y series, usar listas de Trakt como fuente de widgets y delegar la reproducción en un complemento compatible.
- **Skin Variables** es un módulo que usan skins como Arctic Fuse 3 para gestionar accesos directos y widgets.

[Repositorio de jurialmunkey](https://github.com/jurialmunkey/repository.jurialmunkey)

### EspaTV · EspaKodi

- **EspaTV** reúne canales de TDT, contenido de RTVE a la carta, radio, podcasts y documentales. Es la opción del catálogo orientada a televisión española y contenidos en castellano.

[Proyecto EspaTV](https://espakodi.github.io/espatv/)

### Titan BINGIE MOD · AchillesPunks

- **Titan BINGIE MOD** es una skin con una portada de estilo plataforma de streaming, destacados grandes y filas de widgets. Su repositorio incluye los módulos y recursos gráficos que utiliza la skin.

[Repositorio de Titan BINGIE MOD](https://github.com/AchillesPunks/repository.titan.bingie.mod)

### Kodinerds

Incluyo dos complementos de Kodinerds mediante un índice filtrado.

- **Estuary MOD V2 Omega** amplía la interfaz Estuary de Kodi con más opciones de configuración para los menús y las vistas de la biblioteca.
- **PVR Artwork Module** es una dependencia de la skin que obtiene y guarda imágenes para programas de la guía de televisión cuando el sistema PVR está configurado.

[Catálogo de Kodinerds](https://repo.kodinerds.net/)

## Cómo se mantiene

Las fuentes se definen en `fuentes.xml`. GitHub Actions genera el instalador del repositorio y lo publica en GitHub Pages. Kodi consulta los índices configurados y descarga los paquetes desde sus repositorios de origen.

El catálogo incluye complementos de Jacktook, jurialmunkey, EspaTV y Titan BINGIE MOD. Para Kodinerds publico un índice filtrado con **Estuary MOD V2 Omega** y su dependencia **PVR Artwork Module**. Así puedo instalar la skin desde el mismo sitio sin incorporar todo el catálogo de vídeo de Kodinerds.
