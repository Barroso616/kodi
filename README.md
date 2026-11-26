# Barroso616 Repository

Repositorio personal de complementos y skins para Kodi 21 Omega.

Sirve para poder reinstalar Kodi tantas veces como se necesite y recuperar, desde un único repositorio, los complementos que uso habitualmente o que quiero tener a mano. Así tengo centralizadas las fuentes, las skins y las herramientas que considero útiles para montar una instalación desde cero.

## Instalación

1. Descarga el ZIP más reciente desde [Barroso616 Repository](https://barroso616.github.io/kodi/).
2. En Kodi, ve a **Add-ons → Instalar desde un archivo ZIP** y selecciona el archivo descargado.
3. Entra en **Instalar desde repositorio → Barroso616 Repository** y elige los complementos que quieras instalar.

## Cómo se mantiene

Las fuentes se definen en `fuentes.xml`. GitHub Actions genera el instalador del repositorio y lo publica en GitHub Pages. Kodi consulta los índices configurados y descarga los paquetes desde sus repositorios de origen.

El catálogo incluye complementos de Jacktook, jurialmunkey, EspaTV y Titan BINGIE MOD. Para Kodinerds publico un índice filtrado con **Estuary MOD V2 Omega** y su dependencia **PVR Artwork Module**. Así puedo instalar la skin desde el mismo sitio sin incorporar todo el catálogo de vídeo de Kodinerds.
