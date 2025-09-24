# Ruta de Desarrollo de la Aplicación de Validación de Proveedores

Este documento es la **versión actualizada** de la ruta de desarrollo original, ajustada para incluir todas las secciones y preguntas definidas en el formulario final, así como la guía de despliegue en Google Cloud Platform (GCP). Usa este plan para guiar al equipo de desarrollo en las siguientes fases.

---

## 1. Resumen de la Solución

La aplicación permitirá:

1. **Registro de proveedores** con datos básicos y acceso seguro.
2. **Formulario dinámico** con todas las secciones y preguntas definidas.
3. **Carga de archivos**: PDF, JPG, PNG, XLSX (hasta 16 MB).
4. **Estructura en Google Drive**: carpeta principal y subcarpetas por sección.
5. **Persistencia en BD**: datos del proveedor, respuestas y metadatos de archivos.
6. **Dashboard administrativo**: listado, detalle, cambio de estado.

**Stack tecnológico**: Python 3.x, Flask, SQLAlchemy, Google Drive API, PostgreSQL, Jinja2, Tailwind/Bootstrap.

---

## 2. Fase 0: Requerimientos y Alcances (Actualizado)

### 2.1. Secciones y Preguntas del Formulario Final

0. **País del Proveedor**

   * **Campo**: País (lista desplegable de países) \*
   * **Validación**: obligatorio.
   * **Efecto**: condiciona la obligatoriedad y tipos de documentos en secciones posteriores; si el documento no aplica para ese país, se oculta.
   * Ejemplos:

     * **Colombia**: RUT, Cámara de Comercio, Certificado de Existencia Local.
     * **México**: RFC, Constancia de Situación Fiscal.
     * **Perú**: RUC, Certificado de Inscripción.
     * **Otros**: Pasaporte o identificación equivalente.

1. **Información del Proveedor**

   * Razón Social / Nombre Comercial \*
   * Tipo de Proveedor (Natural / Jurídico) \*
   * Cédula o NIT/RUT (etiqueta y validación según país) \*
   * Correo Electrónico \*
   * Teléfono de Contacto \*
   * Dirección Comercial \*

2. **Clasificación (Actividad del Proveedor)**

   * Importador / Fabricante / Distribuidor / Emprendedor / Otro \*

3. **Requisitos Legales**

   * ¿Está registrado y vigente ante la autoridad tributaria? \*
   * Número de Registro Tributario / RUT / RFC / RUC (según país) \*
   * Certificados obligatorios según país (PDF/JPG) \*

     * Colombia, México, Perú u otros.

4. **Estados Financieros**

   * ¿Cuenta con estados financieros del último año? \*
   * Balance General (PDF/XLSX)
   * Estado de Resultados (PDF/XLSX)
   * Flujo de Efectivo (PDF/XLSX)

5. **Aspectos Administrativos y Financieros**

   * Responsable de compras y cartera \* + Observaciones
   * Registros contables \* + Observaciones
   * Método de facturación actual (lista según país) \*

6. **Experiencia Comercial**

   * Años de experiencia en el sector \*
   * Principales clientes \*
   * Referencias Comerciales (PDF/JPG)
   * Certificaciones de calidad \* + Documentos (PDF/JPG)

7. **Capacidad Productiva**

   * Descripción de productos/servicios \*
   * Capacidad de producción mensual \*
   * Instalaciones propias \* + Fotos según país (JPG/PNG)
   * Listado de Equipos y Maquinaria (PDF/XLSX)

8. **Procesos de Empaque y Embalaje**

   * Embalaje adecuado \* + Observaciones
   * Embalaje acorde con el producto \* + Observaciones
   * Condiciones definidas por operaciones \* + Observaciones
   * Impresora de códigos de barras \*
   * Tecnología de lectura (láser/QR) \*
   * Pistolas lectoras \*
   * Fotos de empaque (hasta 3)

9. **Transporte y Despacho**

   * Flota propia \*
   * Envíos última milla \*
   * Transportadoras propias \* + Lista según país
   * Modo de despacho (Dropi / proveedor / ambos) \*
   * Horarios de recepción y despacho \*

10. **Personal y Capacidad Operativa**

    * Nº de personas en almacenamiento/empaque \*
    * Nº de personas en área administrativa \*
    * Observaciones sobre capacidad

11. **Sistemas de Gestión / Canales de Venta**

    * Sistema de inventarios \* + ¿Cuál?
    * WMS \* + ¿Cuál?
    * Software de facturación \*
    * Punto físico \* + Ubicación
    * Canales adicionales (checkbox)

12. **Ubicación y Tipo de Local**

    * Tipo de instalación \*
    * Dirección exacta \*
    * Fotos del local (hasta 3)

13. **Sostenibilidad y Responsabilidad Social**

    * Programa de sostenibilidad \*
    * Escalera de Sostenibilidad \*
    * Niveles 1–4 con preguntas específicas (Section Collapse)

14. **Condiciones Generales de Cumplimiento**

    * Checklist de sitio \*
    * Observaciones adicionales
    * Resultado final \* + Razón si aplica
    * Firmas digitales \*
    * Fecha y cargos

### 2.2. Validaciones y Reglas de Negocio

* Campos obligatorios marcados con `*`.
* Validación de formatos (correo, número, fecha) en front/back.
* Lógica condicional para mostrar/ocultar según país y respuestas.
* Restricción de tipos/tamaños de archivo (hasta 16 MB).

---

## 3. Fases de Implementación (Revisadas)

### Fase 1: Setup Inicial

* Repositorio, entorno, estructuras de carpetas.
* Configuración de Flask, DB y credenciales Drive.
* Definición de `forms_structure.py` con todas las secciones y campos.

### Fase 2: Autenticación y Templates

* Registro/Login de proveedores.
* Plantillas base y navegación (Dashboard, Nueva Validación).
* Renderizado dinámico del formulario completo.

### Fase 3: Procesamiento de Formulario

* Ruta `/validacion` recibe POST con todos los campos.
* Creación de carpeta principal en Drive y subcarpetas por sección.
* Guardado de respuestas y archivos en BD.
* Manejo de errores y transacciones.

### Fase 4: Dashboard y Admin

* Listado de envíos con filtros y enlaces a Drive.
* Detalle de envío con respuestas y descarga de archivos.
* Cambio de estado y notificaciones.

### Fase 5: Pruebas & QA

* Unitarias (modelos, rutas, API Drive).
* Integración en staging.
* UI/UX (condicionales, validaciones).

### Fase 6: Despliegue en GCP

* Preparación de Dockerfile y `run.py` para Cloud Run.
* Configuración de Cloud SQL, Secret Manager y Cloud Build.
* Construcción de imagen con Cloud Build y despliegue a Cloud Run.
* Configuración de OAuth2, dominios autorizados y monitorización.

---

## 4. Cronograma Ajustado

| Semana | Tareas Principales                                         |
| ------ | ---------------------------------------------------------- |
| 1      | Setup, DB, Drive API, `forms_structure.py` completo        |
| 2      | Auth, Templates, frontend dinámico con campos actualizados |
| 3      | Backend POST, Drive folders y subcarpetas, guardado BD     |
| 4      | Admin Dashboard, detalle, cambiar estado, notificaciones   |
| 5      | Pruebas unitarias e integración, correcciones UI/UX        |
| 6      | Despliegue en staging y producción, documentación          |

---

Este documento ahora incluye la **guía de despliegue en GCP** integrada como Fase 6 y consolida todo el ciclo de vida desde el desarrollo hasta producción. Usa esta ruta actualizada para coordinar el lanzamiento en Cloud Run y Cloud SQL.

## 7. Guía de Ambiente de Staging

Un entorno de staging es un espacio intermedio para QA y pruebas sin afectar producción.

### 7.1 Recursos y servicios para staging

* **Cloud SQL**: instancia y BD separadas (e.g., `dropi_staging`).
* **Cloud Run**: servicio independiente (e.g., `dropi-staging`).
* **Secret Manager**: secretos separados (`.env.staging`).
* **Google OAuth2**: URIs de redirección de staging.
* **(Opcional) Cloud Storage**: bucket propio para archivos estáticos o backups.

### 7.2 Archivos de configuración de staging

* **`.env.staging`**:

  ```
  FLASK_ENV=staging
  SECRET_KEY=clave_secreta_staging
  DATABASE_URL=postgresql://usuario_staging:clave@ip:puerto/dropi_staging
  GOOGLE_CLIENT_SECRET_FILE=client_secret_staging.json
  GOOGLE_OAUTH_REDIRECT_URI=https://dropi-staging-xxxx.a.run.app/oauth2callback
  GOOGLE_DRIVE_PARENT_FOLDER_ID=ID_CARPETA_DRIVE_STAGING
  ```
* **`client_secret_staging.json`**: credenciales OAuth2 con URIs de staging.

### 7.3 Pasos de despliegue en staging

1. **Build y push** de imagen Docker para staging:

   ```bash
   docker build -t gcr.io/$PROJECT_ID/dropi-staging .
   docker push gcr.io/$PROJECT_ID/dropi-staging
   ```
2. **Despliegue Cloud Run**:

   ```bash
   gcloud run deploy dropi-staging \
     --image gcr.io/$PROJECT_ID/dropi-staging \
     --region us-central1 \
     --platform managed \
     --concurrency 80 \
     --memory 512Mi \
     --cpu 1 \
     --env-vars-file .env.staging \
     --add-cloudsql-instances $CLOUD_SQL_CONNECTION_NAME \
     --set-secrets SECRET_KEY=projects/$PROJECT_ID/secrets/dropi-staging-secret-key:latest,\
                   DATABASE_URL=projects/$PROJECT_ID/secrets/dropi-staging-db-url:latest,\
                   GOOGLE_CLIENT_SECRET_FILE=projects/$PROJECT_ID/secrets/dropi-staging-google-client-secret:latest,\
                   GOOGLE_OAUTH_REDIRECT_URI=projects/$PROJECT_ID/secrets/dropi-staging-google-oauth-redirect:latest,\
                   GOOGLE_DRIVE_PARENT_FOLDER_ID=projects/$PROJECT_ID/secrets/dropi-staging-google-drive-folder:latest \
     --no-allow-unauthenticated 
   ```
3. **Configurar autenticación** en Cloud Run (Require authentication) para restringir acceso a testers.
4. **Obtener URL** del servicio (`https://dropi-staging-xxxx.a.run.app`) y validar endpoints.
5. **Verificar** que los flujos de OAuth2 funcionen con la URI de staging.

### 7.4 Checklist de staging

* [ ] Instancia Cloud SQL y BD separadas
* [ ] Secret Manager con variables de staging
* [ ] Imagen Docker construida y subida para staging
* [ ] Servicio Cloud Run `dropi-staging` desplegado
* [ ] Variables de entorno y secretos configurados
* [ ] OAuth2 funciona contra `https://dropi-staging-xxxx.a.run.app`
* [ ] Acceso restringido a testers/QA
* [ ] Pruebas E2E exitosas en staging

## 5. CI/CD Automatizado

Para garantizar un proceso de integración y despliegue continuo, añade los siguientes pasos:

1. **Archivo de configuración `cloudbuild.yaml`** en la raíz del proyecto:

   ```yaml
   steps:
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
         '--set-secrets', 'GDRIVE_CREDENTIALS_JSON=projects/${PROJECT_ID}/secrets/drive-credentials:latest'
       ]
   substitutions:
     _CLOUD_SQL_CONNECTION_NAME: "$CLOUD_SQL_CONNECTION_NAME"
   timeout: 1200s
   ```

2. **Configura Triggers de Cloud Build**:

   * Conecta tu repositorio GitHub/GitLab a Cloud Build.
   * Crea un trigger para ramas **`main`** (deploy a producción) y **`develop`** (deploy a staging).
   * Define filtros de tags semánticos (e.g., `v*.*.*`) para releases automatizados.

3. **Ejecución de pruebas automáticas**:

   * Incluye en `cloudbuild.yaml` un paso previo a la build de Docker para:

     ```shell
     pip install -r requirements.txt
     pytest tests/
     ```
   * Fallos en tests detienen el pipeline.

4. **Notificaciones y Reportes**:

   * Usa **Cloud Build Notifications** para enviar alertas a Slack o correo ante fallos.
   * Configura un canal en Slack y una suscripción de Pub/Sub para recibir eventos.

5. **Rollback automático** (opcional):

   * Aprovecha la funcionalidad de **Revision History** de Cloud Run para revertir a la última versión estable desde consola o CLI si el nuevo despliegue falla.

Con estos pasos CI/CD completas tu ciclo de vida de desarrollo: desde el push de código, pruebas, build de imagen, hasta el despliegue automático en staging y producción.

---
