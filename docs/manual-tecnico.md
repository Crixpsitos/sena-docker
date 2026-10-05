# Manual técnico

## Arquitectura y puertos

[Diagrama de arquitectura](arquitectura.png). El navegador o `curl` llega al proxy Nginx (`nginx:1.30-alpine`) por el único puerto publicado. Nginx reenvía las solicitudes a FastAPI (`api-app:1.0.0`, puerto interno 8000), que consulta PostgreSQL (`postgres:18-alpine`, puerto interno 5432). La red `interna` es de tipo bridge; db y api no tienen `ports`. El proxy escucha en el host en `${PROXY_PORT:-8080}`; en este equipo, `.env` usa 8081 porque otro contenedor ocupa 8080.

El volumen nombrado `pgdata` se monta en `/var/lib/postgresql`. PostgreSQL 18 guarda el clúster en `/var/lib/postgresql/18/docker`; montar solo `/var/lib/postgresql/data` no preserva el clúster. `docker compose down` conserva el volumen y `docker compose down -v` lo elimina.

## Configuración y despliegue local

| Variable | Función | Ejemplo no secreto |
|---|---|---|
| `DB_NAME` | Base de datos creada por PostgreSQL y utilizada por la API | `appdb` |
| `DB_USER` | Usuario usado por la API | `postgres` |
| `DB_PORT` | Puerto interno usado por la API | `5432` |
| `DB_ADMIN_PASSWORD` | Contraseña de práctica de la base | `cambiar_por_una_clave_segura` |
| `DB_HOST` | Nombre DNS interno de la base, asignado por Compose | `db` |
| `PROXY_PORT` | Puerto publicado por Nginx en el host | `8080` por defecto |

Requisitos: Docker Engine, el plugin `docker compose` y un puerto de proxy libre. Copiar `.env.example` a `.env`, sustituir la contraseña de ejemplo por una propia y fijar `PROXY_PORT` si 8080 está ocupado. `.env` está ignorado por Git; no se almacenan credenciales en el Compose ni en la API. Ejecutar `docker compose up -d --build`, comprobar `docker compose ps` y consultar `curl http://localhost:8080/health` con el puerto predeterminado, o `curl http://localhost:8081/health` en este equipo. Para detener sin borrar datos: `docker compose down`. Para volver a arrancar: `docker compose up -d`; la API espera a que db esté healthy. El proxy puede devolver 502 brevemente mientras Uvicorn arranca, así que se debe comprobar el servicio antes de cursar tráfico.

## Propuesta de escalamiento

**Despliegue local y remoto.** En local se usa el directorio de trabajo, `build: .`, una red bridge y un volumen administrado por Docker. En un servidor remoto la ruta de trabajo debe ser estable (por ejemplo `/srv/app`), la API consume una etiqueta SHA verificada de GHCR en lugar de `build:`, y el proxy debe exponerse según la política de puertos del servidor. Los secretos se entregan mediante un mecanismo protegido fuera de Git; la disponibilidad requiere supervisión, respaldos del almacenamiento, comprobaciones de salud y un procedimiento de recuperación. `restart: unless-stopped` no sustituye respaldos ni alta disponibilidad.

**Componentes que podrían migrarse.** GHCR puede distribuir imágenes inmutables con etiquetas por commit. Si la carga crece, una base de datos gestionada separaría las copias de seguridad, actualizaciones y disponibilidad de los contenedores de la aplicación; antes de migrarla habría que probar restauración, latencia y conectividad privada. La API y el proxy podrían ejecutarse en un servicio de contenedores con escalado horizontal; habría que retirar el estado del contenedor, habilitar comprobaciones de salud y limitar la exposición de la base de datos. El escalado vertical local no sustituye estas decisiones.

**Protección de datos.** Si la solución llegara a tratar datos personales, se deben definir una finalidad informada y la autorización que corresponda, restringir accesos, proteger datos y credenciales en tránsito y reposo, establecer retención y eliminación, y permitir el ejercicio de los derechos del titular conforme a la Ley 1581 de 2012. Esta práctica solo guarda visitas con identificador y fecha; cualquier ampliación de datos requiere revisar las obligaciones aplicables con el responsable de tratamiento. Esta sección ofrece consideraciones generales, no una interpretación jurídica ni una promesa de cumplimiento automático.