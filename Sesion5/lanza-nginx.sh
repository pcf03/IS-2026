#!/bin/bash
cd "$(dirname "$0")"              # se coloca en la carpeta del script (Sesion5)
docker rm -f nginx 2>/dev/null    # borra un nginx anterior si existe
# publica tu carpeta html en el puerto 80, en modo solo lectura
docker run --rm -d --name nginx -p 80:80 -v "$(pwd)/html:/usr/share/nginx/html:ro" nginx