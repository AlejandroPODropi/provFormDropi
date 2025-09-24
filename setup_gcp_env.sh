#!/bin/bash

# 🚨 CONFIGURA ESTOS DATOS ANTES DE EJECUTAR
PROJECT_ID="validacion-proveedores"    # ID de tu proyecto en GCP
REGION="us-central1"                   # Región (ajusta si es necesario)

# Nombres de los secretos
DB_SECRET_NAME="dropi-staging-db-url"
OAUTH_SECRET_NAME="dropi-staging-oauth-secrets"

echo "🔐 Iniciando autenticación con Google Cloud..."

# Autenticarse con gcloud
gcloud auth login || exit 1
gcloud config set project "$PROJECT_ID" || exit 1
gcloud config set compute/region "$REGION"

echo "✅ Autenticación exitosa. Proyecto: $PROJECT_ID"

# Solicitar datos de configuración
echo "📝 Configuración de la base de datos:"
read -p "URL de la base de datos (postgresql://usuario:password@host:5432/dropi_staging): " DB_URL

echo "📝 Configuración de OAuth2:"
read -p "Google Client ID: " CLIENT_ID
read -p "Google Client Secret: " CLIENT_SECRET

# Crear secreto para la base de datos
echo "🔒 Creando secreto de base de datos..."
echo -n "$DB_URL" > tmp_db_secret.txt
gcloud secrets create "$DB_SECRET_NAME" \
  --replication-policy="automatic" \
  --data-file="tmp_db_secret.txt" 2>/dev/null || echo "⚠️  Ya existe. Agregando nueva versión..."
gcloud secrets versions add "$DB_SECRET_NAME" \
  --data-file="tmp_db_secret.txt"
rm tmp_db_secret.txt

# Crear secreto para OAuth2
echo "🔒 Creando secreto de OAuth2..."
echo -e "client_id=$CLIENT_ID\nclient_secret=$CLIENT_SECRET" > tmp_oauth_secret.txt
gcloud secrets create "$OAUTH_SECRET_NAME" \
  --replication-policy="automatic" \
  --data-file="tmp_oauth_secret.txt" 2>/dev/null || echo "⚠️  Ya existe. Agregando nueva versión..."
gcloud secrets versions add "$OAUTH_SECRET_NAME" \
  --data-file="tmp_oauth_secret.txt"
rm tmp_oauth_secret.txt

# Configurar Cloud Run
echo "🚀 Configurando Cloud Run..."
SERVICE_NAME="dropi-staging"
gcloud run services describe "$SERVICE_NAME" --region "$REGION" 2>/dev/null || \
gcloud run deploy "$SERVICE_NAME" \
  --image="gcr.io/$PROJECT_ID/dropi-staging" \
  --region="$REGION" \
  --platform="managed" \
  --allow-unauthenticated \
  --set-env-vars="FLASK_ENV=staging,FLASK_APP=run.py,FLASK_DEBUG=1" \
  --set-secrets="DATABASE_URL=$DB_SECRET_NAME:latest,GOOGLE_CLIENT_ID=$OAUTH_SECRET_NAME:client_id,GOOGLE_CLIENT_SECRET=$OAUTH_SECRET_NAME:client_secret" \
  --memory="512Mi" \
  --cpu="1" \
  --min-instances="0" \
  --max-instances="10" \
  --port="8080"

# Obtener la URL del servicio
SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --region "$REGION" --format 'value(status.url)')

echo "✅ Configuración completada!"
echo "📌 URL del servicio: $SERVICE_URL"
echo "📌 URL de redirección para OAuth2: $SERVICE_URL/oauth2callback"
echo "👉 Revisa tus secretos aquí: https://console.cloud.google.com/security/secret-manager?project=$PROJECT_ID"
echo "👉 Revisa tu servicio aquí: https://console.cloud.google.com/run/detail/$REGION/$SERVICE_NAME?project=$PROJECT_ID"
