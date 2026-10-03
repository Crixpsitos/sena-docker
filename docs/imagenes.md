# Imágenes utilizadas

| Imagen | Etiqueta | Tamaño | Propósito |
|---|---|---|---|
| postgres | 18-alpine | 433MB | Base de datos del proyecto (PostgreSQL 18 sobre Alpine) |
| nginx | 1.30-alpine | 93.6MB | Proxy inverso que recibe las peticiones y las reenvía a la API |

Todas las imágenes llevan etiqueta explícita; ninguna usa `latest`, para que el despliegue sea reproducible.
