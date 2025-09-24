#!/bin/bash

# Script para configurar variables de entorno en producción

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${YELLOW}Configurando variables de entorno para producción...${NC}"

# Verificar si estamos en el directorio correcto
if [ ! -f "run.py" ]; then
    echo -e "${RED}Error: Este script debe ejecutarse desde el directorio raíz del proyecto${NC}"
    exit 1
fi

# Crear archivo .env si no existe
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}Creando archivo .env...${NC}"
    touch .env
fi

# Función para actualizar o agregar variable de entorno
update_env_var() {
    local key=$1
    local value=$2
    if grep -q "^$key=" .env; then
        # Usar -i '' para macOS
        sed -i '' "s|^$key=.*|$key=$value|" .env
    else
        echo "$key=$value" >> .env
    fi
}

# Configurar variables de entorno
update_env_var "FLASK_ENV" "production"
update_env_var "FLASK_APP" "run.py"
update_env_var "PYTHONUNBUFFERED" "1"
update_env_var "LOG_LEVEL" "INFO"

# Configurar URL de base de datos
DB_URL="postgresql://dropi_user:dropi2025@34.121.34.139:5432/dropi_db"
update_env_var "DATABASE_URL" "$DB_URL"

# Generar y configurar SECRET_KEY si no existe
if ! grep -q "^SECRET_KEY=" .env; then
    SECRET_KEY=$(python3 -c 'import secrets; print(secrets.token_hex(32))')
    update_env_var "SECRET_KEY" "$SECRET_KEY"
fi

# Configurar URL base
BASE_URL="https://34.28.118.171"
update_env_var "BASE_URL" "$BASE_URL"

# Verificar configuración de Google Drive
if [ ! -f "client_secret.json" ]; then
    echo -e "${YELLOW}Advertencia: Archivo client_secret.json no encontrado${NC}"
    echo -e "${YELLOW}Por favor, asegúrate de tener las credenciales de Google Drive configuradas${NC}"
fi

# Configurar permisos
chmod 600 .env

echo -e "${GREEN}Configuración completada.${NC}"
echo -e "${YELLOW}Verificando configuración...${NC}"

# Verificar que las variables estén configuradas
required_vars=("FLASK_ENV" "DATABASE_URL" "SECRET_KEY" "BASE_URL")
for var in "${required_vars[@]}"; do
    if grep -q "^$var=" .env; then
        echo -e "${GREEN}✓ $var configurado${NC}"
    else
        echo -e "${RED}✗ $var no configurado${NC}"
    fi
done

echo -e "${GREEN}Proceso completado.${NC}"
echo -e "${YELLOW}Recuerda reiniciar la aplicación para que los cambios surtan efecto.${NC}" 