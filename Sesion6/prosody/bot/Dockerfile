# Imagen base: Python ya instalado, versión "slim" (más ligera)
FROM python:3.12-slim

# Carpeta de trabajo dentro del contenedor
WORKDIR /app

# Instala las bibliotecas del bot, con la versión exacta que usamos
RUN pip install --no-cache-dir wheel slixmpp==1.8.6

# Copia el código del bot dentro de la imagen
COPY bot.py .

# Comando al arrancar. "-u" hace que los print salgan al instante en "docker logs"
CMD ["python3", "-u", "bot.py"]