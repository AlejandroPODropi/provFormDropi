# Arreglar Error OAuth2 "redirect_uri_mismatch"

## 🔍 Problema Identificado
El error `redirect_uri_mismatch` ocurre porque las URIs de redirección configuradas en Google Cloud Console no incluyen el puerto en el que está corriendo tu aplicación de desarrollo.

## 🛠️ Solución: Actualizar Google Cloud Console

### Paso 1: Acceder a Google Cloud Console
1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Selecciona el proyecto "validacion-proveedores"
3. Ve a **API y servicios** > **Credenciales**

### Paso 2: Editar las Credenciales OAuth 2.0
1. Busca el Client ID: `163697418562-9pv2i7g75u85957nk02smu7aatvuimr6`
2. Haz clic en el ícono de **editar** (lápiz)

### Paso 3: Actualizar URIs de Redirección Autorizadas
Agrega estas URIs en la sección "URIs de redirección autorizadas":

```
http://localhost:5000/oauth2callback
http://127.0.0.1:5000/oauth2callback
http://localhost:5001/oauth2callback
http://127.0.0.1:5001/oauth2callback
http://34.28.118.171/oauth2callback
```

### Paso 4: Actualizar Orígenes JavaScript Autorizados
Agrega estos orígenes en la sección "Orígenes de JavaScript autorizados":

```
http://localhost:5000
http://127.0.0.1:5000
http://localhost:5001
http://127.0.0.1:5001
http://34.28.118.171
```

### Paso 5: Guardar Cambios
1. Haz clic en **Guardar**
2. Espera unos minutos para que los cambios se propaguen

## 🧪 Probar la Solución

### Opción A: Usar Puerto 5000 (Rápido)
1. Cambia el puerto por defecto en `run.py` de 5001 a 5000
2. Reinicia tu aplicación: `python run.py`
3. Accede en: `http://localhost:5000`

### Opción B: Actualizar Google Cloud Console (Recomendado)
1. Sigue los pasos de arriba para agregar el puerto 5001
2. Mantén tu aplicación en el puerto 5001: `http://localhost:5001`

## 📝 Archivos Actualizados
- ✅ `run.py`: Puerto cambiado a 5000 por defecto
- ✅ `client_secret_dev.json`: Ejemplo con múltiples puertos configurados

## ⚠️ Notas Importantes
- Los cambios en Google Cloud Console pueden tardar unos minutos en aplicarse
- Para producción, asegúrate de agregar también la URL real del servidor
- Si usas HTTPS en producción, agrega también las URLs con `https://`

## 🎯 Próximos Pasos
1. Actualizar Google Cloud Console (recomendado)
2. O cambiar el puerto de desarrollo a 5000
3. Probar la autorización de Google Drive
4. Una vez funcionando, sincronizar con producción 