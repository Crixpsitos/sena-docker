# Imágenes utilizadas

| Imagen | Etiqueta | Tamaño | Propósito |
|---|---|---|---|
| postgres | 18-alpine | 433 MB | Base de datos del proyecto (PostgreSQL 18 sobre Alpine) |
| nginx | 1.30-alpine | 93.6 MB | Proxy inverso que recibe las peticiones y las reenvía a la API |
| api-app | 1.0.0 | 243 MB | API FastAPI con acceso a PostgreSQL |

## Comparación multi-etapa

| Construcción | Imagen | Tamaño medido |
|---|---|---|
| Multi-etapa | api-app:1.0.0 | 243 MB |
| Una etapa, pip con caché | api-app:single | 267 MB |

La diferencia medida con `docker images` fue de 24 MB. La API utiliza paquetes distribuidos como ruedas ya compiladas, por lo que la etapa de construcción no elimina herramientas de compilación; en esta comparación evita principalmente que la caché de pip quede en la imagen final. La etiqueta `api-app:single` se eliminó después de medirla.

Las bases y las dependencias tienen etiquetas explícitas; `api-app:latest` solo se creó como ejercicio de etiquetado.
