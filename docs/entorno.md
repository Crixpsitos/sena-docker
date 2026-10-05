# Entorno de desarrollo

## Equipo

| Dato | Valor |
|---|---|
| Equipo | ASUS VivoBook X415JA |
| Sistema operativo | Ubuntu 24.04.5 LTS (noble) |
| Arquitectura | x86_64 (amd64) |
| Memoria RAM | 19 GiB |
| Virtualización | VT-x habilitada |
| Disco libre | 15G en `/` (`df -h /`, medición actual) |
| Integrante 2 | PENDIENTE (completar por el estudiante) |
| Integrante 3 | PENDIENTE (completar por el estudiante) |

## Ruta de instalación

Ruta 2A: Ubuntu nativo, Docker Engine desde el repositorio oficial de Docker. No se usa Docker Desktop.

## Verificación

Salida de `docker --version`:

    Docker version 29.8.1, build 4a63305

Salida de `docker compose version`:

    Docker Compose version v5.5.1

Salida de `docker context ls`:

    NAME        DESCRIPTION                               DOCKER ENDPOINT               ERROR
    default *   Current DOCKER_HOST based configuration   unix:///var/run/docker.sock

`docker run --rm hello-world` imprime «Hello from Docker!», lo que confirma que el motor descarga imágenes y ejecuta contenedores.

## Inconvenientes resueltos

- Espacio en disco: el equipo tenía 9,4 GB libres (92 % usado), por debajo del mínimo de 15 GB de la guía. Se liberó espacio con `apt clean`, `apt autoremove` y `journalctl --vacuum-size` hasta superar los 15 GB.
- Versión de Compose: la guía indica v2.x, pero la versión instalada es v5.5.1, que es posterior y se usa igual con el subcomando `docker compose`.
- Ruta de datos: PostgreSQL 18 almacena el clúster bajo `/var/lib/postgresql/18/docker`; el volumen debe montarse en `/var/lib/postgresql`, no en `/var/lib/postgresql/data`.
