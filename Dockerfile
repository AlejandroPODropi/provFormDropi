# Usa Python 3.9 como base
FROM python:3.9-slim

# Establece el directorio de trabajo
WORKDIR /app

# Instala las dependencias del sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copia los archivos de requisitos primero (para aprovechar la caché de Docker)
COPY requirements.txt .

# Instala las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copia el resto del código
COPY . .

# Eliminar create_tables.py para evitar ejecución automática
RUN rm -f create_tables.py

# Expone el puerto que usará la aplicación
EXPOSE 8080

# Configura las variables de entorno
ENV FLASK_APP=run.py
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

# Crea el script de inicio
RUN echo '#!/bin/bash\n\
echo "=== INICIANDO DROPI VALIDACIÓN DE PROVEEDORES ==="\n\
echo "Ejecutando /app/init_db.py..."\n\
cd /app\n\
python /app/init_db.py\n\
if [ $? -eq 0 ]; then\n\
    echo "Base de datos inicializada exitosamente"\n\
    echo "Iniciando aplicación..."\n\
    exec gunicorn --bind 0.0.0.0:8080 --log-level info --workers 2 --timeout 120 run:app\n\
else\n\
    echo "Error al inicializar la base de datos"\n\
    exit 1\n\
fi' > /app/start.sh && \
chmod +x /app/start.sh

# Comando para ejecutar el script de inicio
CMD ["/app/start.sh"]
