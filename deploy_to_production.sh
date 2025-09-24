#!/bin/bash

# Script de despliegue automatizado a producción
# Eliminación de Google Drive - Migración a Google Cloud Storage

set -e  # Salir si cualquier comando falla

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuración
PROJECT_ID="your-gcp-project-id"  # Cambiar por tu PROJECT_ID
REGION="us-central1"
SERVICE_NAME="dropi-prod"
BUCKET_NAME="dropi-validaciones-prod"

# Funciones de logging
log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_header() {
    echo -e "\n${BLUE}========================================${NC}"
    echo -e "${BLUE}🚀 $1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

# Verificación de prerrequisitos
check_prerequisites() {
    print_header "Verificando Prerrequisitos"
    
    # Verificar que gcloud esté instalado
    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI no está instalado"
        exit 1
    fi
    
    # Verificar que estemos autenticados
    if ! gcloud auth list --filter=status:ACTIVE --format="value(account)" | grep -q .; then
        log_error "No hay cuentas activas en gcloud"
        exit 1
    fi
    
    # Verificar que el proyecto esté configurado
    CURRENT_PROJECT=$(gcloud config get-value project)
    if [ "$CURRENT_PROJECT" != "$PROJECT_ID" ]; then
        log_warning "Proyecto actual: $CURRENT_PROJECT"
        log_info "Configurando proyecto: $PROJECT_ID"
        gcloud config set project $PROJECT_ID
    fi
    
    log_success "Prerrequisitos verificados"
}

# Crear bucket de GCS si no existe
create_gcs_bucket() {
    print_header "Configurando Bucket de GCS"
    
    if gsutil ls -b gs://$BUCKET_NAME &> /dev/null; then
        log_info "Bucket $BUCKET_NAME ya existe"
    else
        log_info "Creando bucket: $BUCKET_NAME"
        gsutil mb -p $PROJECT_ID -c STANDARD -l $REGION gs://$BUCKET_NAME
        
        # Configurar permisos del bucket
        log_info "Configurando permisos del bucket"
        gsutil iam ch allUsers:objectViewer gs://$BUCKET_NAME
    fi
    
    log_success "Bucket de GCS configurado"
}

# Verificar que el código esté listo
verify_code() {
    print_header "Verificando Código"
    
    # Verificar que no haya cambios sin commit
    if [ -n "$(git status --porcelain)" ]; then
        log_error "Hay cambios sin commit. Haz commit antes de desplegar."
        git status
        exit 1
    fi
    
    # Verificar que las pruebas pasen
    log_info "Ejecutando pruebas..."
    if python test_gcs_migration.py; then
        log_success "Pruebas pasaron"
    else
        log_error "Las pruebas fallaron. Corrige los errores antes de desplegar."
        exit 1
    fi
}

# Hacer commit y push de cambios
commit_and_push() {
    print_header "Haciendo Commit y Push"
    
    # Verificar si hay cambios
    if [ -z "$(git status --porcelain)" ]; then
        log_info "No hay cambios para commit"
        return
    fi
    
    # Hacer commit
    log_info "Haciendo commit de cambios..."
    git add .
    git commit -m "feat: Eliminación completa de Google Drive - Migración a GCS [AUTO]"
    
    # Hacer push
    log_info "Haciendo push a main..."
    git push origin main
    
    log_success "Cambios subidos al repositorio"
}

# Verificar despliegue de Cloud Build
check_cloud_build() {
    print_header "Verificando Despliegue de Cloud Build"
    
    log_info "Esperando que Cloud Build complete el despliegue..."
    
    # Esperar hasta 10 minutos por el despliegue
    for i in {1..60}; do
        if gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.conditions[0].status)" 2>/dev/null | grep -q "True"; then
            log_success "Despliegue completado exitosamente"
            return 0
        fi
        
        log_info "Esperando... ($i/60)"
        sleep 10
    done
    
    log_error "Timeout esperando el despliegue"
    return 1
}

# Verificar funcionamiento post-despliegue
verify_deployment() {
    print_header "Verificando Funcionamiento Post-Despliegue"
    
    # Obtener URL del servicio
    SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --format="value(status.url)")
    
    if [ -z "$SERVICE_URL" ]; then
        log_error "No se pudo obtener la URL del servicio"
        return 1
    fi
    
    log_info "URL del servicio: $SERVICE_URL"
    
    # Verificar health check
    log_info "Verificando health check..."
    if curl -f -s "$SERVICE_URL/health" > /dev/null; then
        log_success "Health check exitoso"
    else
        log_error "Health check falló"
        return 1
    fi
    
    # Verificar logs recientes
    log_info "Verificando logs recientes..."
    gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=$SERVICE_NAME" --limit=10 --format="table(timestamp,severity,textPayload)"
    
    log_success "Verificación post-despliegue completada"
}

# Configurar variables de entorno en Cloud Run
update_environment_variables() {
    print_header "Actualizando Variables de Entorno"
    
    log_info "Actualizando variables de entorno en Cloud Run..."
    
    # Variables a configurar
    gcloud run services update $SERVICE_NAME \
        --region=$REGION \
        --set-env-vars="GCS_BUCKET_NAME=$BUCKET_NAME" \
        --set-env-vars="GCS_PROJECT_ID=$PROJECT_ID" \
        --set-env-vars="GCS_USE_SIGNED_URLS=true" \
        --set-env-vars="GCS_SIGNED_URL_EXPIRATION=3600" \
        --set-env-vars="USE_GCS=true" \
        --quiet
    
    log_success "Variables de entorno actualizadas"
}

# Monitoreo inicial
initial_monitoring() {
    print_header "Monitoreo Inicial"
    
    log_info "Monitoreando logs por errores críticos..."
    
    # Verificar errores en los últimos 5 minutos
    gcloud logging read "resource.type=cloud_run_revision AND resource.labels.service_name=$SERVICE_NAME AND severity>=ERROR AND timestamp>=\"$(date -d '5 minutes ago' -u +%Y-%m-%dT%H:%M:%SZ)\"" \
        --limit=20 --format="table(timestamp,severity,textPayload)"
    
    log_info "Monitoreo inicial completado"
}

# Función principal
main() {
    print_header "DESPLIEGUE A PRODUCCIÓN - ELIMINACIÓN DE GOOGLE DRIVE"
    
    log_info "Iniciando despliegue de la eliminación de Google Drive a producción"
    log_info "Proyecto: $PROJECT_ID"
    log_info "Servicio: $SERVICE_NAME"
    log_info "Bucket: $BUCKET_NAME"
    
    # Confirmación del usuario
    echo
    read -p "¿Estás seguro de que quieres desplegar a producción? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        log_warning "Despliegue cancelado por el usuario"
        exit 0
    fi
    
    # Ejecutar pasos de despliegue
    check_prerequisites
    create_gcs_bucket
    verify_code
    update_environment_variables
    commit_and_push
    check_cloud_build
    verify_deployment
    initial_monitoring
    
    print_header "🎉 DESPLIEGUE COMPLETADO EXITOSAMENTE"
    
    log_success "La eliminación de Google Drive ha sido desplegada a producción"
    log_info "Próximos pasos:"
    log_info "1. Monitorear la aplicación durante las próximas 24-48 horas"
    log_info "2. Verificar que los usuarios puedan subir archivos correctamente"
    log_info "3. Revisar logs para detectar cualquier problema"
    log_info "4. Confirmar que no hay errores de Google Drive"
    
    echo
    log_warning "IMPORTANTE: Monitorea cuidadosamente durante las primeras 48 horas"
    log_warning "Si hay problemas, usa el plan de rollback documentado"
}

# Manejo de errores
trap 'log_error "Error en línea $LINENO. Despliegue falló."; exit 1' ERR

# Ejecutar función principal
main "$@" 