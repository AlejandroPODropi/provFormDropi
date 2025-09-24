# 🚦 Guía de Ambiente de Staging - DROPI Validación de Proveedores

## ¿Qué es el ambiente de staging?
Un entorno intermedio entre desarrollo y producción, donde puedes probar nuevas funcionalidades, QA y despliegues sin afectar a usuarios reales.

---

## 1. Recursos separados para staging
- **Cloud SQL**: Instancia y base de datos exclusiva para staging
- **Cloud Run**: Servicio independiente (ej: `dropi-staging`)
- **Secret Manager**: Variables sensibles propias
- **Google OAuth2**: URIs de redirección de staging
- **(Opcional) Cloud Storage**: Bucket separado

---

## 2. Archivos de configuración

### `.env.staging` (ejemplo)
```env
FLASK_ENV=staging
SECRET_KEY=una_clave_secreta_staging
DATABASE_URL=postgresql://usuario_staging:clave@IP_O_HOST:PUERTO/dropi_staging
GOOGLE_CLIENT_SECRET_FILE=client_secret_staging.json
GOOGLE_OAUTH_REDIRECT_URI=https://staging-tuapp.a.run.app/oauth2callback
GOOGLE_DRIVE_PARENT_FOLDER_ID=ID_DE_LA_CARPETA_STAGING
```

### `client_secret_staging.json`
Descárgalo desde Google Cloud Console, asegurándote de incluir los URIs de redirección de staging.

---

## 3. Pasos para desplegar en staging
1. Crea la base de datos Cloud SQL y usuario exclusivo
2. Configura los secretos en Secret Manager
3. Sube el código a Cloud Run como servicio `dropi-staging`
4. Asigna variables de entorno y secretos
5. Configura OAuth2 en Google Cloud Console para el dominio de staging
6. (Opcional) Configura dominio personalizado: `staging.tuapp.com`
7. Limita el acceso a testers/QA

---

## 4. Checklist de staging
- [ ] Base de datos Cloud SQL separada
- [ ] Secret Manager y variables propias
- [ ] OAuth2 configurado para staging
- [ ] Cloud Run con servicio independiente
- [ ] Bucket de Cloud Storage separado (opcional)
- [ ] Acceso restringido
- [ ] Documentación de endpoints y credenciales

---

## 5. Buenas prácticas
- Nunca mezcles datos de staging y producción
- Usa credenciales y carpetas de Drive separadas
- Haz pruebas de extremo a extremo antes de liberar a producción
- Documenta los cambios y flujos probados en staging

---

## 6. Referencias
- [DEPLOYMENT.md](DEPLOYMENT.md)
- [README.md](README.md)
- [GOOGLE_OAUTH_SOLUTION.md](GOOGLE_OAUTH_SOLUTION.md)

---

## **Paso 5 (Revisado): Desplegar en Cloud Run para staging**

### **1. Prepara el Dockerfile**
Primero, vamos a verificar que tienes un Dockerfile correcto. Debería verse así:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_APP=run.py
ENV FLASK_ENV=staging
ENV PYTHONUNBUFFERED=1
ENV FLASK_DEBUG=1

CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--log-level", "debug", "run:app"]
```

### **2. Construye y sube la imagen**
Ejecuta estos comandos en tu terminal:

```bash
docker build -t gcr.io/tu-proyecto/dropi-staging .

gcloud auth configure-docker

docker push gcr.io/tu-proyecto/dropi-staging
```

### **3. Despliega en Cloud Run**
1. Ve a Google Cloud Console → Cloud Run
2. Haz clic en "Create Service"
3. Configura el servicio:
   - **Name**: `dropi-staging`
   - **Region**: `us-central1` (o la que prefieras)
   - **Image**: `gcr.io/tu-proyecto/dropi-staging`
   - **Memory**: 512Mi
   - **CPU**: 1
   - **Concurrency**: 80
   - **Autoscaling**: Mínimo 0, máximo 10

4. En "Variables & Secrets", agrega:
   ```
   FLASK_ENV=staging
   SECRET_KEY=(usa el secreto dropi-staging-secret-key)
   DATABASE_URL=(usa el secreto dropi-staging-db-url)
   GOOGLE_CLIENT_SECRET_FILE=(usa el secreto dropi-staging-google-client-secret)
   GOOGLE_OAUTH_REDIRECT_URI=(usa el secreto dropi-staging-google-oauth-redirect)
   GOOGLE_DRIVE_PARENT_FOLDER_ID=(usa el secreto dropi-staging-google-drive-folder)
   ```

5. En "Authentication":
   - Selecciona "Require authentication"

6. Haz clic en "Create"

### **4. Obtén la URL del servicio**
Una vez desplegado, Cloud Run te dará una URL como:
```
https://dropi-staging-xxxxx-xx.a.run.app
```

Esta es la URL que necesitaremos para configurar OAuth2.

---

### **Checklist para este paso**
- [ ] Dockerfile verificado
- [ ] Imagen construida y subida a GCR
- [ ] Servicio Cloud Run creado
- [ ] Variables de entorno configuradas
- [ ] URL del servicio obtenida

---

**Avísame cuando hayas completado estos pasos o si necesitas ayuda con alguno de ellos.  
Una vez que tengamos el servicio desplegado, podremos obtener la URL y configurar OAuth2 correctamente.** 

## **Paso 1: Preparar el repositorio para GitHub**

### **1. Crear archivo `.gitignore`**
Primero, vamos a crear un archivo `.gitignore` para evitar subir archivos sensibles:

```bash
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
.venv/
venv/
ENV/

# IDE
.idea/
.vscode/
*.swp
*.swo

# Archivos sensibles
*.env
client_secret*.json
*.pem
*.key

# Logs
*.log

# Archivos temporales
tmp_uploads/
```

### **2. Inicializar el repositorio Git**
```bash
# Inicializar Git
git init

# Agregar todos los archivos
git add .

# Hacer el primer commit
git commit -m "Initial commit: DROPI Validación de Proveedores"
```

### **3. Crear repositorio en GitHub**
1. Ve a https://github.com/new
2. Nombre del repositorio: `provFormDropi`
3. Descripción: "Sistema de validación de proveedores DROPI"
4. Visibilidad: Private
5. No inicialices con README (ya tenemos uno)

### **4. Conectar y subir a GitHub**
```bash
# Agregar el repositorio remoto
git remote add origin https://github.com/TU_USUARIO/provFormDropi.git

# Subir el código
git push -u origin main
```

### **5. Crear rama de staging**
```bash
# Crear y cambiar a la rama staging
git checkout -b staging

# Subir la rama staging
git push -u origin staging
```

---

### **Checklist para este paso**
- [ ] Archivo `.gitignore` creado
- [ ] Repositorio Git inicializado
- [ ] Primer commit realizado
- [ ] Repositorio GitHub creado
- [ ] Código subido a GitHub
- [ ] Rama `staging` creada y subida

---

**Avísame cuando hayas completado estos pasos o si necesitas ayuda con alguno de ellos.  
Una vez que tengamos el código en GitHub, podremos configurar el despliegue automático a Cloud Run para staging.** 