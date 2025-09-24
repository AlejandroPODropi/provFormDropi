# Ruta de Desarrollo: Migración de Google Drive a Google Cloud Storage

Este plan describe los pasos para reemplazar la funcionalidad de almacenamiento en Google Drive por Google Cloud Storage (GCS) en la aplicación DROPI Validación de Proveedores, aprovechando el despliegue ya existente en GCP.

---

## Fase 0 – Análisis y Diseño

1. **Revisión de requisitos**
   - Inventariar todos los puntos donde se usa la API de Drive: subidas, listados, descargas.
   - Definir esquemas de rutas en GCS, por ejemplo: `providers/{id}/{seccion}/{filename}`.
   - Decidir política de acceso: Signed URLs vs. buckets públicos con IAM.

2. **Diseño de la solución**
   - Crear bucket de GCS (e.g. `dropi-validaciones-prod`), con versionamiento y ciclo de vida.
   - Asignar roles IAM al Service Account de la app:
     - `roles/storage.objectAdmin` para subir/borrar.
     - `roles/storage.objectViewer` para descargar.
   - Diseñar API interna:
     ```python
     def upload_to_gcs(file_stream, filename, provider_id, section) -> str:
         ...
     def get_download_url(blob_path) -> str:
         ...
     ```

---

## Fase 1 – Infraestructura en GCP

1. **Crear bucket**
   - GCP Console → Cloud Storage → Create bucket `dropi-validaciones-prod`.
   - Seleccionar ubicación regional, habilitar versioning.

2. **Configurar IAM**
   - IAM & Admin → Service Accounts → asignar roles:
     - `Storage Object Admin`
     - `Storage Object Viewer`

3. **Provisionar variables/secrets**
   - Definir `GCS_BUCKET_NAME` en Secret Manager o Cloud Run env var.

---

## Fase 2 – Refactorizar Backend

1. **Instalar dependencia**
   ```bash
   pip install google-cloud-storage
   ```

2. **Crear utilitario** (`app/storage.py`)
   ```python
   from google.cloud import storage
   import os

   BUCKET_NAME = os.environ['GCS_BUCKET_NAME']
   client = storage.Client()
   bucket = client.bucket(BUCKET_NAME)

   def upload_to_gcs(file_stream, filename, provider_id, section):
       blob_path = f"{provider_id}/{section}/{filename}"
       blob = bucket.blob(blob_path)
       blob.upload_from_file(file_stream, content_type=file_stream.content_type)
       return blob.generate_signed_url(expiration=3600)

   def delete_from_gcs(blob_path):
       bucket.blob(blob_path).delete()
   ```

3. **Reemplazar uso de Drive** en endpoints:
   ```python
   # Antes
   url = upload_to_drive(...)
   # Después
   url = upload_to_gcs(file_stream, filename, provider_id, section)
   ```

4. **Eliminar código de Drive** y dependencias (`google-api-python-client`).

---

## Fase 3 – Adaptar Frontend

1. **Direct uploads (opcional)**
   - Generar Signed Policy Document para uploads directos al bucket.
2. **Descarga**
   - UI muestra enlaces a Signed URLs devueltos por backend.
3. **Validaciones**
   - Asegurar tipos y tamaños en el cliente.

---

## Fase 4 – Pruebas Unitarias & de Integración

1. **Mocks de GCS**
   - Simular `storage.Client()` y métodos de blob.
2. **Pruebas e2e en staging**
   - Subir archivo, verificar bucket y descarga.
3. **Regresión**
   - Validar funcionalidades existentes.

---

## Fase 5 – CI/CD

1. **Actualizar `cloudbuild.yaml`** para instalar `google-cloud-storage` y correr tests:
   ```yaml
   steps:
   - name: 'python'
     entrypoint: 'bash'
     args:
       - '-c'
       - |
         pip install -r requirements.txt
         pytest tests/
   - name: 'gcr.io/cloud-builders/docker'
     args: ['build', '-t', 'gcr.io/${PROJECT_ID}/validacion-proveedores:$SHORT_SHA', '.']
   - name: 'gcr.io/cloud-builders/docker'
     args: ['push', 'gcr.io/${PROJECT_ID}/validacion-proveedores:$SHORT_SHA']
   - name: 'gcr.io/cloud-builders/gcloud'
     args:
       [
         'run', 'deploy', 'validacion-proveedores',
         '--image', 'gcr.io/${PROJECT_ID}/validacion-proveedores:$SHORT_SHA',
         '--region', 'us-central1',
         '--platform', 'managed',
         '--allow-unauthenticated',
         '--add-cloudsql-instances', '$_CLOUD_SQL_CONNECTION_NAME',
         '--set-secrets', 'GCS_BUCKET_NAME=projects/${PROJECT_ID}/secrets/gcs-bucket-name:latest'
       ]
   substitutions:
     _CLOUD_SQL_CONNECTION_NAME: "$CLOUD_SQL_CONNECTION_NAME"
   timeout: 1200s
   ```

2. **Triggers**
   - Ramas `main` → producción, `develop` → staging.
   - Tags semánticos (`v*.*.*`) para releases.

---

## Fase 6 – Despliegue en Staging

1. **Variables**
   ```
   GCS_BUCKET_NAME=dropi-validaciones-staging
   ```

2. **Deploy** en Cloud Run (`dropi-staging`).
3. **Pruebas manuales** de upload/descarga.

---

## Fase 7 – Despliegue en Producción

1. Actualizar `GCS_BUCKET_NAME=dropi-validaciones-prod`.
2. Deploy en Cloud Run (`dropi-prod`).
3. Verificar uploads en bucket.

---

## Fase 8 – Monitoreo y Limpieza

1. **Alertas**
   - Cloud Monitoring para errores y latencia.
2. **Reglas de ciclo de vida**
   - Borrar objetos antiguos tras X días.
3. **Documentación**
   - Actualizar README con detalles de GCS.

---

### Cronograma sugerido

| Semana | Actividad                                |
| ------ | ---------------------------------------- |
| 1      | Análisis y diseño                        |
| 2      | Infraestructura GCP                      |
| 3      | Refactorizar Backend                     |
| 4      | Adaptar Frontend                         |
| 5      | Pruebas                                  |
| 6      | CI/CD, Staging y Producción              |
| 7      | Monitoreo y limpieza                     |
