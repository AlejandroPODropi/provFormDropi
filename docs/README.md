# 🚀 DROPI - Sistema de Validación de Proveedores

Sistema web para la validación y gestión de proveedores con integración a Google Drive API.

## 🌐 **Aplicación en Producción**

**URL:** https://dropi-prod-5mnyfprq2a-uc.a.run.app

### 🔐 **Credenciales de Administrador**
- **Email:** `admin@dropi.co`
- **Contraseña:** `Admin123`

## ✨ **Características Principales**

- ✅ **Autenticación de usuarios** con dominio @dropi.co
- ✅ **Validación de proveedores** (Naturales y Jurídicos)
- ✅ **Integración con Google Drive** para almacenamiento de documentos
- ✅ **Formularios dinámicos** por país y tipo de proveedor
- ✅ **Panel de administración** con estadísticas
- ✅ **Sistema de estados** (Pendiente, Aprobado, Rechazado)
- ✅ **Interfaz moderna y responsiva**

## 🏗️ **Arquitectura**

- **Backend:** FastAPI (Python)
- **Base de datos:** PostgreSQL (Google Cloud SQL)
- **Despliegue:** Google Cloud Run
- **Autenticación:** Google OAuth2
- **Almacenamiento:** Google Drive API
- **Frontend:** Bootstrap 5 + JavaScript

## 🚀 **Despliegue Rápido**

### Prerrequisitos
- Python 3.9+
- Google Cloud SDK
- Docker (opcional)

### Instalación Local

1. **Clonar el repositorio:**
```bash
git clone <repository-url>
cd provFormDropi
```

2. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

3. **Configurar variables de entorno:**
```bash
cp env.template .env
# Editar .env con tus credenciales
```

4. **Ejecutar la aplicación:**
```bash
python run.py
```

La aplicación estará disponible en: http://localhost:5001

## 🔧 **Configuración de Google OAuth2**

### Para Desarrollo Local

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un proyecto o selecciona uno existente
3. Habilita las APIs:
   - Google Drive API
   - Google+ API
4. Crea credenciales OAuth 2.0
5. Agrega URIs de redirección autorizadas:
   ```
   http://localhost:5000/oauth2callback
   http://localhost:5001/oauth2callback
   http://127.0.0.1:5000/oauth2callback
   http://127.0.0.1:5001/oauth2callback
   ```

### Para Producción

Agrega la URI de producción:
```
https://dropi-prod-5mnyfprq2a-uc.a.run.app/oauth2callback
```

## 📊 **Estructura de la Base de Datos**

### Tablas Principales

- **`dropi_user`**: Usuarios del sistema (empleados Dropi)
- **`submission`**: Validaciones de proveedores
- **`field_response`**: Respuestas de campos dinámicos

### Estados de Validación

- `PENDIENTE`: Validación en proceso
- `APROBADO`: Proveedor aprobado
- `RECHAZADO`: Proveedor rechazado

## 🎯 **Flujo de Trabajo**

1. **Registro/Login** de empleado Dropi
2. **Conectar Google Drive** (OAuth2)
3. **Completar formulario** de validación
4. **Subir documentos** requeridos
5. **Revisión y aprobación** por administrador

## 🔒 **Seguridad**

- Autenticación requerida para todas las rutas
- Validación de dominio @dropi.co
- Tokens OAuth2 seguros
- Variables de entorno para credenciales
- HTTPS en producción

## 📁 **Estructura del Proyecto**

```
provFormDropi/
├── app/                    # Aplicación FastAPI
│   ├── routes/            # Rutas de la aplicación
│   ├── templates/         # Plantillas HTML
│   ├── static/           # Archivos estáticos
│   └── models.py         # Modelos de base de datos
├── migrations/           # Migraciones de base de datos
├── logs/                # Archivos de log
├── requirements.txt     # Dependencias Python
├── run.py              # Script de inicio
└── Dockerfile          # Configuración Docker
```

## 🛠️ **Comandos Útiles**

### Desarrollo
```bash
# Ejecutar en modo desarrollo
python run.py

# Ejecutar con Gunicorn
gunicorn --config gunicorn.conf.py run:app

# Crear migración
alembic revision --autogenerate -m "Descripción"

# Aplicar migraciones
alembic upgrade head
```

### Producción
```bash
# Construir imagen Docker
docker build -t dropi-app .

# Desplegar en Cloud Run
gcloud run deploy dropi-prod --image gcr.io/dropi-validacion-2025/dropi-prod:latest
```

## 📞 **Soporte**

- **Documentación técnica:** [DEPLOYMENT.md](DEPLOYMENT.md)
- **Solución OAuth2:** [GOOGLE_OAUTH_SOLUTION.md](GOOGLE_OAUTH_SOLUTION.md)
- **Credenciales admin:** [ADMIN_CREDENTIALS.md](ADMIN_CREDENTIALS.md)

## 📄 **Licencia**

Este proyecto es propiedad de DROPI y está destinado para uso interno.

---

**Versión:** 1.0.0  
**Última actualización:** Junio 2025  
**Estado:** ✅ **En Producción** 