#!/bin/bash
# Lanza Prosody en la red "pruebas", con el puerto XMPP abierto y config/datos persistentes.
#   --rm              borra el contenedor al pararlo (los datos se quedan en ./data)
#   -d                lo deja en segundo plano
#   --network pruebas lo mete en la red virtual, para que el bot lo encuentre por nombre
#   -p 5222:5222      5222 es el puerto estándar de clientes XMPP; lo abrimos al host
#   -v .../etc/prosody    monta tu config local dentro del contenedor
#   -v .../data           monta tu carpeta data donde Prosody guarda usuarios y certificados
docker run --rm -d --name prosody --network pruebas \
  -p 5222:5222 \
  -v $(pwd)/etc/prosody:/etc/prosody \
  -v $(pwd)/data:/var/lib/prosody \
  unclev/prosody-docker-extended:0.10