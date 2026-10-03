# Requisitos de infraestructura

## Componentes

| Componente | Imagen base | Puerto interno | Requisito clave |
|---|---|---|---|
| Proxy inverso | nginx:1.30-alpine | 80 | Enrutar las peticiones a la API |
| API backend | python:3.14-slim | 8000 | Conexión a la base de datos |
| Base de datos | postgres:18-alpine | 5432 | Almacenamiento persistente (volumen) |

## Requisitos

| # | Requisito de infraestructura | Criterio de aceptación |
|---|---|---|
| RI-01 | Los tres servicios se ejecutan en contenedores independientes. | `docker compose ps` muestra tres servicios en estado up. |
| RI-02 | Solo el proxy inverso está expuesto al exterior. | El servicio db no tiene sección `ports` y no responde desde el host. |
| RI-03 | Los datos de la base persisten a los reinicios. | Tras `docker compose down` y `docker compose up -d`, la información sigue disponible. |
| RI-04 | La solución opera con 4 GB de memoria RAM. | `docker stats` no supera ese consumo con los tres servicios arriba. |
| RI-05 | La configuración sensible no está escrita en el código. | Las credenciales llegan por variables de entorno; `.env` no está versionado y existe `.env.example`. |
| RI-06 | La API arranca solo cuando la base de datos está lista. | `docker compose ps` muestra db como healthy antes de que api quede up. |
| RI-07 | La API se ejecuta con un usuario sin privilegios. | `docker compose exec api whoami` devuelve `appuser`. |
| RI-08 | Ninguna imagen usa la etiqueta latest. | `grep -r "latest" Dockerfile docker-compose.yml` no devuelve imágenes con esa etiqueta. |
| RI-09 | Los servicios se recuperan tras reiniciar el equipo. | Los tres servicios tienen `restart: unless-stopped` en el Compose. |
| RI-10 | La imagen de la API está publicada en un registry. | La imagen aparece en Packages de GHCR y `docker pull` la descarga. |
| RI-OS-01 | La solución funciona en Windows 10/11 con WSL2. | Dentro de Ubuntu (WSL2), `docker compose up -d --build` y `curl http://localhost:8080/health` responden. |
| RI-OS-02 | La solución funciona en Ubuntu 22.04/24.04/26.04. | `docker compose up -d --build` y `curl http://localhost:8080/health` responden. |
| RI-OS-03 | La solución funciona en macOS 13+ con Colima. | Con `colima start` activo, `docker compose up -d --build` y `curl http://localhost:8080/health` responden. |
