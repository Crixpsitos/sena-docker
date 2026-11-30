# Despliegue de aplicaciones y servicios en contenedores Docker

**Estudiante:** CRISTIAN ANDRES PEÑA MONTEALEGRE

Práctica SENA GFPI-F-135: Nginx actúa como proxy inverso de una API FastAPI; la API consulta PostgreSQL y cuenta visitas en un volumen persistente. Los tres servicios comparten una red interna y solo Nginx publica un puerto. Ver [requisitos](docs/requisitos.md), [arquitectura](docs/arquitectura.png), [manual técnico](docs/manual-tecnico.md) y [pruebas realizadas](docs/pruebas.md).

## Requisitos

Docker Engine y el plugin Docker Compose, usados mediante `docker compose`. Se verificaron Docker Engine 29.8.1 y Compose v5.5.1 en Ubuntu 24.04.5 LTS x86_64. Se necesita un puerto libre para el proxy y espacio para las imágenes y el volumen. El ejemplo publica 8080; si está ocupado, cambiar `PROXY_PORT` en `.env`. Las instrucciones de Windows y macOS no se probaron en este equipo. Los datos del equipo y la ruta de instalación local están en [entorno](docs/entorno.md).

## Instalación del motor en Ubuntu

Usar Ubuntu nativo y el repositorio oficial de Docker; no se requiere Docker Desktop. Los comandos siguientes preparan el repositorio e instalan Engine, Buildx y Compose:

```bash
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Cerrar la sesión y entrar de nuevo para usar el grupo `docker`, que concede privilegios equivalentes a los de root. Verificar con `docker --version`, `docker compose version` y `docker context ls` (contexto `default`).

## Instalación en Windows 10/11 con WSL2

En PowerShell con los permisos necesarios, habilitar WSL2 e instalar Ubuntu:

```powershell
wsl --install --no-distribution
wsl --update
wsl --install -d Ubuntu-24.04 --web-download
```

En Ubuntu WSL2, habilitar systemd en `/etc/wsl.conf`:

```ini
[boot]
systemd=true
```

Desde Windows ejecutar `wsl --shutdown`, volver a entrar a Ubuntu y repetir **dentro de WSL2** los pasos de instalación de Docker Engine y Compose indicados para Ubuntu. No se usa Docker Desktop. Comprobar que `docker context ls` señala `default` y ejecutar allí la aplicación.

## Instalación en macOS 13+ con Colima

Instalar Homebrew previamente; después instalar las herramientas e iniciar la máquina de Colima:

```bash
brew install docker docker-compose colima
colima start --cpu 2 --memory 4 --disk 20
```

Registrar la ruta real de plugins de Homebrew en `cliPluginsExtraDirs` de `~/.docker/config.json`, conservando las demás claves del archivo. Elegir la ruta según el resultado de `brew --prefix` (`/opt/homebrew` o `/usr/local`):

```json
{
  "cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]
}
```

En un equipo con Homebrew bajo `/usr/local`, sustituir `/opt/homebrew` por `/usr/local`. Confirmar `docker compose version` y que el contexto de Docker corresponde a Colima antes de desplegar.

## Inicio y operación

```bash
cp .env.example .env
docker compose up -d --build
docker compose ps
curl http://localhost:8080/health
```

Antes de `up`, reemplazar en `.env` la contraseña de ejemplo por una clave de práctica propia. `.env` está ignorado por Git. Si 8080 está ocupado, configurar `PROXY_PORT=8081` u otro puerto libre en `.env` y usar ese puerto también en `curl` (en este equipo se verificó `curl http://localhost:8081/health`). Para conservar datos al detener los servicios: `docker compose down`; `docker compose down -v` **borra** el volumen de PostgreSQL. Si el proxy responde 502 durante el inicio, verificar con `docker compose ps` y repetir la petición cuando la API haya arrancado.

## Publicación de la imagen

El [workflow de GitHub Actions](.github/workflows/publicar-imagen.yml) construye la imagen en cambios integrados en `main` y etiquetas `v*.*.*`, y la publica en `ghcr.io/crixpsitos/sena-docker` usando el `GITHUB_TOKEN` del workflow. No se publicó ninguna imagen desde este entorno: enlace de la corrida, etiqueta y `docker pull` están **PENDIENTE (completar por el estudiante)** en [despliegue automatizado](docs/despliegue-automatizado.md). En un servidor se debe fijar una etiqueta `sha-` verificada, no `latest`, y proporcionar las credenciales fuera del repositorio; el job SSH es solo un borrador documental.