#!/bin/bash

# Configura el proyecto
PROJECT_ID=$(gcloud config get-value project)
REGION="us-central1"

# Crea los secretos en Secret Manager
echo "Creando secretos en Secret Manager..."

# Base de datos
echo -n "Ingresa la URL de la base de datos (postgresql://usuario:password@host:5432/dropi_staging): "
read DB_URL
echo -n "$DB_URL" | gcloud secrets create dropi-staging-db-url --data-file=-

# Google OAuth2
echo -n "Ingresa el Google Client ID: "
read CLIENT_ID
echo -n "$CLIENT_ID" | gcloud secrets create dropi-staging-google-client-id --data-file=-

echo -n "Ingresa el Google Client Secret: "
read CLIENT_SECRET
echo -n "$CLIENT_SECRET" | gcloud secrets create dropi-staging-google-client-secret --data-file=-

# Obtiene la URL del servicio
SERVICE_URL=$(gcloud run services describe dropi-staging --platform managed --region $REGION --format 'value(status.url)')

echo "Configuración completada!"
echo "URL del servicio: $SERVICE_URL"
echo "Asegúrate de actualizar las URIs de redirección en Google Cloud Console con:"
echo "$SERVICE_URL/oauth2callback" 