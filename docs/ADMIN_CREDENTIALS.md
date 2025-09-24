# 🔐 DROPI - Credenciales de Administrador

## 🌐 **Aplicación en Producción**

**URL:** https://dropi-prod-5mnyfprq2a-uc.a.run.app

## 👤 **Usuario Administrador Principal**

**Email:** `admin@dropi.co`  
**Contraseña:** `Admin123`  
**Permisos:** Administrador completo  
**Estado:** ✅ **FUNCIONANDO CORRECTAMENTE**

## 🚀 **Acceso al Sistema**

1. **Visita:** https://dropi-prod-5mnyfprq2a-uc.a.run.app
2. **Ingresa las credenciales:**
   - Email: `admin@dropi.co`
   - Contraseña: `Admin123`
3. **Una vez autenticado**, tendrás acceso al dashboard administrativo

**🔐 Autenticación Verificada:** El sistema de login ha sido probado y funciona correctamente.

## 🎯 **Funcionalidades de Administrador**

- ✅ **Ver todas las validaciones** de proveedores
- ✅ **Cambiar estados** de validaciones (Pendiente → Aprobado/Rechazado)
- ✅ **Acceder a estadísticas** completas del sistema
- ✅ **Descargar archivos** subidos por los usuarios
- ✅ **Gestionar usuarios** del sistema
- ✅ **Filtrar y buscar** validaciones por diferentes criterios
- ✅ **Ver detalles completos** de cada validación

## 📊 **Panel de Administración**

### Estadísticas Disponibles
- **Total de validaciones** en el sistema
- **Validaciones pendientes** de revisión
- **Validaciones aprobadas** y rechazadas
- **Proveedores únicos** validados
- **Actividad por empleado** de Dropi

### Gestión de Validaciones
- **Lista completa** de todas las validaciones
- **Filtros por estado** (Pendiente, Aprobado, Rechazado)
- **Búsqueda por proveedor** (nombre, identificación, email)
- **Ordenamiento** por fecha, estado, empleado
- **Paginación** para manejar grandes volúmenes

## 🔧 **Crear Más Administradores**

Para crear usuarios administradores adicionales, puedes:

### Opción 1: Usar el Script de Creación
```bash
# Conectarse al servidor de producción
gcloud run services describe dropi-prod --region us-central1

# Ejecutar el script de creación
python create_admin_user.py "Nombre Completo" "email@dropi.co" "contraseña"
```

### Opción 2: Crear desde la Base de Datos
```sql
-- Conectar a la base de datos PostgreSQL
-- Insertar nuevo usuario administrador
INSERT INTO dropi_user (nombre, email, password, is_admin, is_active, fecha_registro)
VALUES (
    'Nombre del Administrador',
    'nuevo.admin@dropi.co',
    'hash_de_la_contraseña',
    TRUE,
    TRUE,
    CURRENT_TIMESTAMP
);
```

### Opción 3: Convertir Usuario Existente
```sql
-- Convertir un usuario existente en administrador
UPDATE dropi_user 
SET is_admin = TRUE 
WHERE email = 'usuario.existente@dropi.co';
```

## 🔒 **Seguridad y Mejores Prácticas**

### Contraseñas Seguras
- **Longitud mínima:** 8 caracteres
- **Complejidad:** Combinar mayúsculas, minúsculas, números y símbolos
- **Ejemplo de contraseña segura:** `Admin2025!@#`

### Gestión de Accesos
- **Revisar regularmente** los usuarios administradores
- **Desactivar cuentas** de empleados que ya no trabajen en Dropi
- **Cambiar contraseñas** periódicamente
- **Usar autenticación de dos factores** cuando sea posible

### Auditoría
- **Logs de acceso** disponibles en Cloud Run
- **Historial de cambios** de estado en validaciones
- **Registro de actividades** de administradores

## 🚨 **Notas de Seguridad**

⚠️ **IMPORTANTE:** 
- Este archivo contiene credenciales sensibles
- **NO subir** a repositorios públicos
- **Cambiar las contraseñas** en producción regularmente
- **Eliminar este archivo** después de la configuración inicial
- **Usar variables de entorno** para credenciales en producción

## 📞 **Soporte Técnico**

### Problemas Comunes

1. **Error de login:**
   - Verificar que el email sea exactamente `admin@dropi.co`
   - Verificar que la contraseña sea exactamente `Admin123`
   - Limpiar cookies del navegador si es necesario

2. **Acceso denegado al panel admin:**
   - Verificar que el usuario tenga `is_admin = TRUE` en la base de datos
   - Verificar que el usuario esté activo (`is_active = TRUE`)

3. **Problemas con Google Drive:**
   - Verificar configuración OAuth2 en Google Cloud Console
   - Agregar URI de redirección: `https://dropi-prod-5mnyfprq2a-uc.a.run.app/oauth2callback`

### Contacto
- **Desarrollador:** Equipo de desarrollo DROPI
- **Documentación:** [README.md](README.md)
- **Solución OAuth2:** [GOOGLE_OAUTH_SOLUTION.md](GOOGLE_OAUTH_SOLUTION.md)

## 📋 **Checklist de Configuración**

- [ ] **Usuario administrador creado** y funcionando
- [ ] **Acceso al panel admin** verificado
- [ ] **Funcionalidades básicas** probadas
- [ ] **Google Drive conectado** correctamente
- [ ] **Base de datos** inicializada
- [ ] **Logs de aplicación** funcionando
- [ ] **Seguridad** configurada correctamente

---

**Sistema de Validación de Proveedores DROPI - v1.0.0**  
**Última actualización:** Junio 2025  
**Estado:** ✅ **Producción Activa** 