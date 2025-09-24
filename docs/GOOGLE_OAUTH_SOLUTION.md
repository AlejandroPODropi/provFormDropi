# 🔧 Solución Completa: Google Drive OAuth2 (Flujo Usuario Final)

## 🌐 **Aplicación en Producción**

**URL:** https://dropi-prod-5mnyfprq2a-uc.a.run.app

## 📋 Problema Típico

**Error:** `⚠️ Error con Google Drive. Guardando en modo desarrollo.`

**Causa:** El archivo `client_secret.json` o la configuración de Google Cloud Console no incluye los URIs de redirección correctos para el puerto/local/producción, causando error `redirect_uri_mismatch`.

## ✅ Diagnóstico y Solución

- **Flujo OAuth2 implementado:** El sistema usa OAuth2 de usuario final (no Service Account). Cada usuario conecta su cuenta de Google Drive.
- **Configuración local y producción:** Debes registrar todos los URIs de redirección usados (localhost, puertos, y dominio de producción) en Google Cloud Console.

## 🚀 Solución Paso a Paso

### 1. Actualizar Google Cloud Console

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Selecciona tu proyecto: **`dropi-validacion-2025`**
3. Ve a **APIs y servicios > Credenciales**
4. Edita tu cliente OAuth2 (Client ID)
5. En "URIs de redirección autorizados" agrega TODOS los que uses:

#### **URIs de Redirección Autorizadas:**
```
https://dropi-prod-5mnyfprq2a-uc.a.run.app/oauth2callback
http://localhost:5000/oauth2callback
http://127.0.0.1:5000/oauth2callback
http://localhost:5001/oauth2callback
http://127.0.0.1:5001/oauth2callback
```

6. En "Orígenes de JavaScript autorizados" agrega:

#### **Orígenes de JavaScript Autorizados:**
```
https://dropi-prod-5mnyfprq2a-uc.a.run.app
http://localhost:5000
http://127.0.0.1:5000
http://localhost:5001
http://127.0.0.1:5001
```

7. **Guarda los cambios** y espera unos minutos para que se propaguen.

### 2. Verifica tu `client_secret.json`

Debe contener los mismos URIs de redirección y orígenes que configuraste en la consola.

### 3. Prueba el flujo OAuth2

1. **Accede a la aplicación:** https://dropi-prod-5mnyfprq2a-uc.a.run.app
2. **Inicia sesión** con `admin@dropi.co` / `Admin123`
3. **Haz clic en "Conectar Google Drive"**
4. **Sigue el flujo de autorización de Google**
5. Si todo está bien, verás "✅ Autorización con Google Drive exitosa!"

### 4. Troubleshooting

#### Error: `redirect_uri_mismatch`
- **Causa:** La URI de redirección no está registrada en Google Cloud Console
- **Solución:** Agregar la URI exacta a las "URIs de redirección autorizadas"

#### Error: `invalid_request`
- **Causa:** Parámetros incorrectos en la solicitud OAuth2
- **Solución:** Verificar que no haya parámetros `device_id` o `device_name` en la URL

#### Error: `access_denied`
- **Causa:** Usuario canceló la autorización
- **Solución:** Intentar nuevamente el flujo de autorización

### 5. Producción (Cloud Run, Cloud SQL, etc)

- ✅ **URI de producción agregada:** `https://dropi-prod-5mnyfprq2a-uc.a.run.app/oauth2callback`
- ✅ **Secret Manager configurado** para credenciales
- ✅ **Variables de entorno** configuradas en Cloud Run
- ✅ **Flujo OAuth2 funcionando** en el dominio real

## 🛠️ Mejores Prácticas

- **Nunca subas tu `client_secret.json` real al repo.** Usa variables de entorno o Secret Manager.
- **Para cada entorno (dev, prod),** asegúrate de registrar todos los URIs necesarios.
- **Si cambias de puerto o dominio,** actualiza la consola y el archivo json.
- **Para producción,** usa siempre HTTPS.

## 🔧 **Configuración Actual de Producción**

### Variables de Entorno en Cloud Run
```bash
FLASK_ENV=production
FLASK_APP=run.py
DATABASE_URL=postgresql://dropi_user:password@host:5432/dropi_prod
GOOGLE_CLIENT_ID=your-client-id.googleusercontent.com
GOOGLE_CLIENT_SECRET=your-client-secret
SECRET_KEY=your-secret-key
```

### Secret Manager
- `dropi-prod-db-url`: URL de la base de datos
- `dropi-prod-oauth-secrets`: Credenciales OAuth2
- `dropi-prod-secret-key`: Clave secreta de Flask

## 📞 Soporte y Recursos

- [GOOGLE_OAUTH_FIX.md](GOOGLE_OAUTH_FIX.md): Guía rápida de solución de errores comunes
- [Documentación oficial OAuth2](https://developers.google.com/identity/protocols/oauth2)
- [Cloud Run deployment](DEPLOYMENT.md)
- [Credenciales admin](ADMIN_CREDENTIALS.md)

## 🎯 **Estado Actual**

- ✅ **Aplicación desplegada** en Google Cloud Run
- ✅ **Base de datos PostgreSQL** configurada
- ✅ **Usuario administrador** creado (`admin@dropi.co`)
- ✅ **OAuth2 configurado** para Google Drive
- ✅ **URIs de redirección** actualizadas en Google Cloud Console
- ✅ **Secret Manager** configurado
- ✅ **Variables de entorno** configuradas

## 🚨 **Problemas Resueltos**

1. **Error de Gunicorn:** Se agregó variable global `app` en `run.py`
2. **Error de base de datos:** Se corrigió formato de URL de la base de datos
3. **Error de OAuth2:** Se actualizaron URIs de redirección en Google Cloud Console
4. **Usuario administrador:** Se corrigió email de `admin@dropi.com` a `admin@dropi.co`

---

**Última actualización:** Junio 2025  
**Estado:** ✅ **Producción Activa**  
**URL:** https://dropi-prod-5mnyfprq2a-uc.a.run.app 