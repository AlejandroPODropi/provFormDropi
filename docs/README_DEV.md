# Configuración de Desarrollo - DROPI Validación de Proveedores

## Puerto de Desarrollo

La aplicación está configurada para ejecutarse en el **puerto 5001** en ambiente de desarrollo para evitar conflictos con servicios de macOS que utilizan el puerto 5000 (Control Center, AirPlay).

## Configuración Automática

El archivo `.env` contiene la configuración predeterminada:

```
PORT=5001
FLASK_ENV=development
FLASK_DEBUG=True
```

## Ejecución

### Comando Simple
```bash
python run.py
```

La aplicación se ejecutará automáticamente en: `http://localhost:5001`

### Comandos Alternativos
```bash
# Con puerto específico (sobrescribe .env)
PORT=5002 python run.py

# En modo producción
FLASK_ENV=production python run.py
```

## Resolución de Conflictos de Puerto

Si experimentas problemas con el puerto 5001, puedes:

1. **Verificar puertos ocupados:**
   ```bash
   lsof -i :5001
   ```

2. **Usar puerto alternativo:**
   ```bash
   PORT=5002 python run.py
   ```

3. **Actualizar configuración:**
   ```bash
   echo "PORT=5002" > .env
   ```

## Estado Actual

✅ Puerto 5001 configurado como predeterminado  
✅ Aplicación funcionando correctamente  
✅ Autenticación OAuth2 con Google Drive operativa  
✅ Base de datos SQLite conectada  
✅ Todas las rutas principales funcionando  

## URLs Principales

- **Login:** http://localhost:5001/login
- **Dashboard:** http://localhost:5001/dashboard  
- **Nueva Validación:** http://localhost:5001/validacion
- **Admin Panel:** http://localhost:5001/admin 

## Modo Desarrollo vs Producción

- **Desarrollo:** Archivos se guardan localmente en `tmp_uploads/`.
- **Producción:** Archivos se suben a Google Drive del usuario autenticado vía OAuth2.
- Para credenciales admin, ver [ADMIN_CREDENTIALS.md](ADMIN_CREDENTIALS.md).
- Para guía completa, ver [README.md](README.md).

# Funcionalidad: Eliminación de Validaciones (Administrador)

## Descripción
Permite a los administradores eliminar cualquier validación de proveedor desde el panel de administración. Esta acción elimina la validación, todas sus respuestas asociadas y los registros de archivos relacionados.

## Flujo de Uso

1. **Acceso al Panel de Validaciones**
   - Ingresar como usuario administrador.
   - Navegar a `Administración > Todas las Validaciones`.

2. **Botón de Eliminar**
   - En la tabla de validaciones, cada fila tiene un botón "Eliminar" (ícono de papelera y texto).
   - También está disponible en la vista de detalle de cada validación.

3. **Confirmación**
   - Al hacer clic en "Eliminar", se muestra una página de confirmación con detalles de la validación y advertencia de acción irreversible.
   - El usuario puede cancelar o confirmar la eliminación.

4. **Eliminación**
   - Al confirmar, la validación y todas sus respuestas se eliminan de la base de datos.
   - Se muestra un mensaje de éxito y se redirige a la lista de validaciones.

## Seguridad
- Solo usuarios con rol de administrador pueden ver y usar los botones de eliminación.
- Se requiere confirmación explícita antes de eliminar.
- Se registra en logs la acción de eliminación (ID, proveedor, usuario que elimina).

## Pruebas
- Se ha probado la funcionalidad tanto manualmente como con script automatizado (`test_delete_functionality.py`).
- El botón de eliminar es visible y funcional en todas las vistas relevantes.

## Recomendaciones
- Usar esta función con precaución, ya que la eliminación es permanente.
- Para pruebas, se puede usar el script `create_test_submission.py` para crear validaciones de ejemplo. 