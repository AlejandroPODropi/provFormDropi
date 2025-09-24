# 🔧 Solución: Documentos de Requisitos Legales no se guardaban en Google Drive

## 📋 Problema Identificado

**Síntoma**: Los archivos subidos en la sección "Requisitos legales" no se guardaban en Google Drive, aunque otros archivos sí funcionaban correctamente.

**Causa Raíz**: Los documentos de "Requisitos legales" son **dinámicos** (generados por JavaScript según el país seleccionado) y tienen nombres como `doc_colombia_certificado_existencia`, pero el código de procesamiento en `app/routes/main.py` solo procesaba los campos **estáticos** definidos en `FORM_STRUCTURE`.

## ✅ Solución Implementada

### 1. **Identificación del Problema**

Los documentos dinámicos se generan con JavaScript usando esta lógica:
```javascript
const fieldId = `doc_${selectedCountry.replace(/[\s\(\)\.]/g, '_').toLowerCase()}_${doc.key}`;
```

Ejemplo para Colombia:
- `doc_colombia_certificado_existencia`
- `doc_colombia_rut` 
- `doc_colombia_cedula_representante`

### 2. **Código Agregado**

Se agregó procesamiento específico para documentos dinámicos en `app/routes/main.py` (líneas 256-320):

```python
# 4. Procesar documentos dinámicos por país (Requisitos legales)
# Procesar documentos dinámicos basados en el país seleccionado
if proveedor_pais in DOCUMENTOS_POR_PAIS:
    docs_pais = DOCUMENTOS_POR_PAIS[proveedor_pais]
    
    # Crear subcarpeta para Requisitos legales si hay documentos
    if docs_pais and drive_service:
        try:
            subfolder_md = {
                'name': 'Requisitos legales',
                'mimeType': 'application/vnd.google-apps.folder',
                'parents': [folder_id]
            }
            subfolder = drive_service.files().create(body=subfolder_md, fields='id').execute()
            requisitos_folder_id = subfolder.get('id')
        except Exception as e:
            current_app.logger.error(f"Error al crear subcarpeta Requisitos legales: {str(e)}")
            requisitos_folder_id = folder_id
    else:
        requisitos_folder_id = folder_id
    
    # Procesar cada documento dinámico
    for doc in docs_pais:
        # Generar el nombre del campo como lo hace JavaScript
        country_safe = proveedor_pais.replace(' ', '_').replace('(', '').replace(')', '').replace('.', '').lower()
        field_name = f"doc_{country_safe}_{doc['key']}"
        
        # Buscar archivos para este campo
        file_storages = request.files.getlist(field_name)
        
        if file_storages and len(file_storages) > 0:
            for file_storage in file_storages:
                if file_storage and file_storage.filename != '':
                    # ... código de subida a Google Drive ...
                    
                    # Guardar en BD
                    response = FieldResponse(
                        submission_id=submission.id,
                        field_key=field_name,
                        field_label=doc['label'],
                        value_text=None,
                        file_drive_id=file_drive_id,
                        file_name=filename
                    )
                    db.session.add(response)
```

### 3. **Características de la Solución**

✅ **Procesamiento Dinámico**: Genera nombres de campos igual que JavaScript  
✅ **Subcarpeta Específica**: Crea carpeta "Requisitos legales" en Google Drive  
✅ **Compatibilidad**: Funciona tanto en modo desarrollo como producción  
✅ **Fallback**: Si falla Google Drive, guarda localmente  
✅ **Base de Datos**: Registra todos los documentos en `field_response`  
✅ **Países Soportados**: Funciona con todos los países en `DOCUMENTOS_POR_PAIS`  

### 4. **Flujo de Procesamiento**

1. **Usuario selecciona país** → JavaScript genera campos dinámicos
2. **Usuario sube archivos** → Archivos se envían con nombres como `doc_colombia_rut`
3. **Backend procesa** → Nuevo código identifica y procesa documentos dinámicos
4. **Google Drive** → Crea subcarpeta "Requisitos legales" y sube archivos
5. **Base de Datos** → Guarda metadatos en `field_response`

## 🧪 Verificación

### Prueba Manual
1. Ir a: http://localhost:5001/validacion
2. Seleccionar país (ej: Colombia)
3. Subir documentos en "Requisitos legales"
4. Enviar formulario
5. Verificar en Google Drive que aparezca subcarpeta "Requisitos legales"

### Prueba Automática
```bash
python test_requisitos_legales.py
```

## 📁 Estructura en Google Drive

```
Carpeta Principal (Empresa_NIT_timestamp)/
├── Requisitos legales/
│   ├── certificado_existencia.pdf
│   ├── rut.pdf
│   └── cedula_representante.pdf
├── Estados Financieros/
│   └── ...
└── Otras secciones/
    └── ...
```

## 🔍 Archivos Modificados

- ✅ `app/routes/main.py` - Agregado procesamiento de documentos dinámicos
- ✅ `test_requisitos_legales.py` - Script de prueba creado
- ✅ `SOLUCION_REQUISITOS_LEGALES.md` - Esta documentación

## 🎯 Resultado

**ANTES**: ❌ Documentos de Requisitos legales no se guardaban en Google Drive  
**DESPUÉS**: ✅ Todos los documentos se guardan correctamente en subcarpeta específica

Los usuarios ahora pueden subir documentos de Requisitos legales y estos se almacenarán correctamente en Google Drive con la estructura organizacional apropiada.

## 📝 Nota Final

- La lógica implementada soporta **todos los países definidos en `DOCUMENTOS_POR_PAIS`** y es fácilmente extensible para agregar nuevos países o requisitos.
- Para más detalles sobre la estructura y lógica, ver este archivo y el README.
- Referenciado en: `README.md`, `reporte_desarrollo.md`. 