#!/bin/bash

# 🚀 Script de Despliegue a Producción - DROPI Validación de Proveedores
# Configura el proyecto
PROJECT_ID="dropi-validacion-2025"
REGION="us-central1"
SERVICE_NAME="dropi-prod"

echo "🔐 Iniciando configuración de producción..."
echo "Proyecto: $PROJECT_ID"
echo "Región: $REGION"
echo "Servicio: $SERVICE_NAME"

# Autenticarse con gcloud
gcloud auth login || exit 1
gcloud config set project "$PROJECT_ID" || exit 1
gcloud config set compute/region "$REGION"

echo "✅ Autenticación exitosa. Proyecto: $PROJECT_ID"

# Solicitar datos de configuración
echo "📝 Configuración de la base de datos:"
read -p "URL de la base de datos (postgresql://usuario:password@host:5432/dropi_prod): " DB_URL

echo "📝 Configuración de OAuth2:"
read -p "Google Client ID: " CLIENT_ID
read -p "Google Client Secret: " CLIENT_SECRET

echo "📝 Configuración de seguridad:"
read -p "SECRET_KEY (o presiona Enter para generar automáticamente): " SECRET_KEY

# Generar SECRET_KEY si no se proporcionó
if [ -z "$SECRET_KEY" ]; then
    SECRET_KEY=$(openssl rand -hex 32)
    echo "🔑 SECRET_KEY generada automáticamente: $SECRET_KEY"
fi

# Crear secreto para la base de datos
echo "🔒 Creando secreto de base de datos..."
echo -n "$DB_URL" > tmp_db_secret.txt
gcloud secrets create "dropi-prod-db-url" \
  --replication-policy="automatic" \
  --data-file="tmp_db_secret.txt" 2>/dev/null || echo "⚠️  Ya existe. Agregando nueva versión..."
gcloud secrets versions add "dropi-prod-db-url" \
  --data-file="tmp_db_secret.txt"
rm tmp_db_secret.txt

# Crear secreto para OAuth2
echo "🔒 Creando secreto de OAuth2..."
echo -e "client_id=$CLIENT_ID\nclient_secret=$CLIENT_SECRET" > tmp_oauth_secret.txt
gcloud secrets create "dropi-prod-oauth-secrets" \
  --replication-policy="automatic" \
  --data-file="tmp_oauth_secret.txt" 2>/dev/null || echo "⚠️  Ya existe. Agregando nueva versión..."
gcloud secrets versions add "dropi-prod-oauth-secrets" \
  --data-file="tmp_oauth_secret.txt"
rm tmp_oauth_secret.txt

# Crear secreto para SECRET_KEY
echo "🔒 Creando secreto de SECRET_KEY..."
echo -n "$SECRET_KEY" > tmp_secret_key.txt
gcloud secrets create "dropi-prod-secret-key" \
  --replication-policy="automatic" \
  --data-file="tmp_secret_key.txt" 2>/dev/null || echo "⚠️  Ya existe. Agregando nueva versión..."
gcloud secrets versions add "dropi-prod-secret-key" \
  --data-file="tmp_secret_key.txt"
rm tmp_secret_key.txt

# Construir y subir imagen Docker
echo "🐳 Construyendo imagen Docker..."
docker build -t "gcr.io/$PROJECT_ID/$SERVICE_NAME" .

echo "📤 Subiendo imagen a Container Registry..."
gcloud auth configure-docker
docker push "gcr.io/$PROJECT_ID/$SERVICE_NAME"

# Desplegar en Cloud Run
echo "🚀 Desplegando en Cloud Run..."
gcloud run deploy "$SERVICE_NAME" \
  --image="gcr.io/$PROJECT_ID/$SERVICE_NAME" \
  --region="$REGION" \
  --platform="managed" \
  --allow-unauthenticated \
  --set-env-vars="FLASK_ENV=production,FLASK_APP=run.py" \
  --set-secrets="DATABASE_URL=dropi-prod-db-url:latest,GOOGLE_CLIENT_ID=dropi-prod-oauth-secrets:client_id,GOOGLE_CLIENT_SECRET=dropi-prod-oauth-secrets:client_secret,SECRET_KEY=dropi-prod-secret-key:latest" \
  --memory="1Gi" \
  --cpu="2" \
  --min-instances="1" \
  --max-instances="20" \
  --port="8080" \
  --concurrency="80" \
  --timeout="300"

# Obtener la URL del servicio
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --region "$REGION" --format 'value(status.url)')

echo "✅ Despliegue completado!"
echo "📌 URL del servicio: $SERVICE_URL"
echo "📌 URL de redirección para OAuth2: $SERVICE_URL/oauth2callback"
echo ""
echo "🔧 Próximos pasos:"
echo "1. Actualizar Google Cloud Console con la nueva URL de redirección:"
echo "   $SERVICE_URL/oauth2callback"
echo "2. Probar la aplicación en: $SERVICE_URL"
echo "3. Verificar que OAuth2 funcione correctamente"
echo ""
echo "👉 Revisa tus secretos aquí: https://console.cloud.google.com/security/secret-manager?project=$PROJECT_ID"
echo "👉 Revisa tu servicio aquí: https://console.cloud.google.com/run/detail/$REGION/$SERVICE_NAME?project=$PROJECT_ID" 