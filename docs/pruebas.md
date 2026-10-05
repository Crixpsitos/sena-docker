# Pruebas de validación

Pruebas realizadas en Ubuntu 24.04.5 LTS con Docker Engine 29.8.1 y Docker Compose v5.5.1. El puerto 8080 estaba ocupado por otro contenedor; el archivo `.env` local fija `PROXY_PORT=8081` sin modificar el valor predeterminado del repositorio.

## Arranque desde cero y API

Comandos: `docker compose down -v`, `docker compose up -d --build`, `docker compose ps`, `curl http://localhost:8081/health`, `curl http://localhost:8081/db` y dos llamadas a `curl http://localhost:8081/visitas`.

Salida observada:

```text
Volume sena-docker_pgdata Removed
Container sena-docker-db-1 Healthy
Container sena-docker-api-1 Started
Container sena-docker-proxy-1 Started
api    Up             8000/tcp
db     Up (healthy)   5432/tcp
proxy  Up             0.0.0.0:8081->80/tcp, [::]:8081->80/tcp
/health  {"status":"ok"}
/db      {"database":"ok","version":"PostgreSQL 18.6 on x86_64-pc-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit"}
/visitas {"visitas":1}
/visitas {"visitas":2}
```

Conclusión: los tres servicios arrancan por separado; solo Nginx publica un puerto del host y la API responde a través del proxy.

## Red interna y usuario

Comandos: `docker compose exec -T api python -c "import socket; print(socket.gethostbyname('db'))"` y `docker compose exec -T api whoami`.

```text
172.20.0.2
appuser
```

Conclusión: `db` se resuelve dentro de la red privada y la API corre sin privilegios de root.

## Persistencia

Comandos: `docker compose down`, `docker compose up -d` y `curl http://localhost:8081/visitas`.

```text
db: Up (healthy)
Primer curl inmediato: HTTP 502
Segundo curl tras arrancar Uvicorn: {"visitas":3}
```

El primer 502 ocurrió mientras el proxy ya estaba disponible pero Uvicorn aún no aceptaba conexiones; el log de Nginx mostró `connect() failed (111: Connection refused)`. Conclusión: los datos persistieron en `sena-docker_pgdata` al reiniciar sin `-v`.

## Aislamiento de PostgreSQL

Comandos: `docker compose port db 5432`, `docker inspect --format 'PortBindings={{json .HostConfig.PortBindings}} Ports={{json .NetworkSettings.Ports}}' "$(docker compose ps -q db)"` y `curl --max-time 3 http://localhost:5432`.

```text
docker compose port db 5432: invalid IP:0
Código de salida: 0
PortBindings={} Ports={"5432/tcp":null}
curl: (7) Failed to connect to localhost port 5432 after 0 ms: Couldn't connect to server
```

Conclusión: la base no tiene puerto publicado. En esta instalación Compose v5.5.1 imprime `invalid IP:0` pero devuelve código 0 para `docker compose port db 5432`; no es una comprobación fiable de fallo por código de salida, así que se contrastó con los bindings y la conexión desde el host.

## Memoria

Comando: `docker stats --no-stream $(docker compose ps -q)`.

```text
sena-docker-api-1     44.83MiB / 19.28GiB
sena-docker-db-1      27.73MiB / 19.28GiB
sena-docker-proxy-1   4.773MiB / 19.28GiB
Total observado:      77.333MiB
```

Conclusión: la muestra puntual de los tres contenedores está muy por debajo de 4 GiB; no es una medición del máximo de carga.