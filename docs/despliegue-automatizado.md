# Despliegue automatizado

El workflow [publicar-imagen.yml](../.github/workflows/publicar-imagen.yml) construye y publica en GHCR al integrar cambios en `main` o crear una etiqueta `v*.*.*`. La ruta obtenida del remoto `git@github.com:Crixpsitos/sena-docker.git`, convertida a minúsculas para GHCR, es `ghcr.io/crixpsitos/sena-docker`. Aquí no se ejecutó ninguna acción remota ni se publicó una imagen.

| Evidencia | Valor |
|---|---|
| Enlace a una corrida en verde | PENDIENTE (completar por el estudiante) |
| Etiqueta publicada y comprobada en GHCR | PENDIENTE (completar por el estudiante) |
| Verificación mediante `docker pull` | PENDIENTE (completar por el estudiante) |

## Job de despliegue, solo como propuesta

Este bloque **no** forma parte del workflow activo. Necesita un servidor preparado, los tres secretos indicados y una clave pública del servidor validada previamente en `known_hosts` del ejecutor; sin esos requisitos no debe activarse.

```yaml
desplegar:
  needs: construir-y-publicar
  if: github.ref == 'refs/heads/main'
  runs-on: ubuntu-latest
  environment: produccion
  steps:
    - name: Actualizar servicios en el servidor
      env:
        SERVIDOR_SSH_KEY: ${{ secrets.SERVIDOR_SSH_KEY }}
        SERVIDOR_HOST: ${{ secrets.SERVIDOR_HOST }}
        SERVIDOR_USUARIO: ${{ secrets.SERVIDOR_USUARIO }}
      run: |
        install -m 700 -d ~/.ssh
        printf '%s\n' "$SERVIDOR_SSH_KEY" > ~/.ssh/id_ed25519
        chmod 600 ~/.ssh/id_ed25519
        ssh -o BatchMode=yes -i ~/.ssh/id_ed25519 "$SERVIDOR_USUARIO@$SERVIDOR_HOST" 'cd /srv/app && docker compose pull && docker compose up -d'
```

El servidor debe tener en `/srv/app` un Compose preparado para **consumir** la imagen en vez de construirla; se sustituye `sha-xxxxxxx` por la etiqueta SHA que realmente se haya publicado y verificado. Ejemplo de la parte que cambia:

```yaml
services:
  api:
    image: ghcr.io/crixpsitos/sena-docker:sha-xxxxxxx
    env_file: .env
    environment:
      DB_HOST: db
```

No se utiliza `build:` ni la etiqueta `latest` en el servidor. El servicio `db` conserva `pgdata:/var/lib/postgresql`, `proxy` es el único que publica un puerto y las variables sensibles se proporcionan fuera de Git. El servidor necesita permiso de lectura del paquete GHCR si es privado. La etiqueta SHA debe actualizarse en el Compose remoto antes de `docker compose pull`.

## Explicación para el estudiante

**BORRADOR: el estudiante debe reescribirlo con sus propias palabras.** Al subir cambios a `main`, Actions descarga el código, prepara Buildx, se autentica en GHCR con `GITHUB_TOKEN` y publica la imagen con una etiqueta basada en el commit. Tras verificar la corrida y la etiqueta, el servidor puede actualizar su Compose para apuntar a esa etiqueta y ejecutar `docker compose pull && docker compose up -d` desde `/srv/app`. Para automatizar ese paso harían falta acceso al servidor y secretos `SERVIDOR_SSH_KEY`, `SERVIDOR_HOST` y `SERVIDOR_USUARIO`, además de verificar la identidad SSH del servidor; no están configurados aquí. Un rollback consistiría en volver a fijar en el Compose remoto una etiqueta `sha-` anterior que ya se haya comprobado y repetir `pull` y `up -d`, sin borrar el volumen de PostgreSQL.