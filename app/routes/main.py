from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, session, jsonify
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from app import db
from app.models import DropiUser, Submission, FieldResponse, SubmissionStatus, ProviderType
from app.forms_structure import FORM_STRUCTURE, DOCUMENTOS_POR_PAIS, CIUDADES_POR_DEPARTAMENTO
from app.storage_compat import get_storage_manager
from datetime import datetime
import json

main_bp = Blueprint('main', __name__)

# Directorio temporal para guardar archivos antes de subirlos
TMP_UPLOAD_FOLDER = os.path.join(os.getcwd(), 'tmp_uploads')
os.makedirs(TMP_UPLOAD_FOLDER, exist_ok=True)

def create_mock_folder():
    """Crear carpeta simulada para desarrollo"""
    import uuid
    return str(uuid.uuid4())

def upload_file_mock(file_path, folder_id, filename):
    """Simular subida de archivo para desarrollo"""
    import uuid
    # En desarrollo, solo movemos el archivo a una carpeta local
    local_storage = os.path.join(TMP_UPLOAD_FOLDER, 'mock_storage')
    os.makedirs(local_storage, exist_ok=True)
    
    import shutil
    destination = os.path.join(local_storage, filename)
    shutil.move(file_path, destination)
    
    return str(uuid.uuid4())  # Retornar un ID simulado

def upload_file_with_storage_manager(file_stream, provider_id, section, filename):
    """
    Subir archivo usando el nuevo sistema de almacenamiento
    
    Args:
        file_stream: Stream del archivo
        provider_id: ID del proveedor
        section: Sección del formulario
        filename: Nombre del archivo
        
    Returns:
        str: ID del archivo subido
    """
    try:
        storage_manager = get_storage_manager()
        result = storage_manager.upload_file(file_stream, provider_id, section, filename)
        
        if result['success']:
            current_app.logger.info(f"Archivo subido exitosamente con {result['storage_type']}: {filename}")
            return result['file_id']
        else:
            current_app.logger.error(f"Error al subir archivo: {result['error']}")
            # Fallback a modo mock
            return upload_file_mock(None, None, filename)
            
    except Exception as e:
        current_app.logger.error(f"Error en upload_file_with_storage_manager: {str(e)}")
        # Fallback a modo mock
        return upload_file_mock(None, None, filename)

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal del usuario"""
    # Obtener estadísticas del usuario
    if current_user.is_admin:
        # Admin ve todas las submissions
        total_submissions = Submission.query.count()
        pending_submissions = Submission.query.filter_by(status=SubmissionStatus.PENDIENTE).count()
        approved_submissions = Submission.query.filter_by(status=SubmissionStatus.APROBADO).count()
        rejected_submissions = Submission.query.filter_by(status=SubmissionStatus.RECHAZADO).count()
        
        # Obtener últimas submissions
        submissions = Submission.query.order_by(Submission.timestamp.desc()).limit(10).all()
    else:
        # Empleados ven solo sus submissions
        total_submissions = Submission.query.filter_by(dropi_user_id=current_user.id).count()
        pending_submissions = Submission.query.filter_by(
            dropi_user_id=current_user.id, 
            status=SubmissionStatus.PENDIENTE
        ).count()
        approved_submissions = Submission.query.filter_by(
            dropi_user_id=current_user.id, 
            status=SubmissionStatus.APROBADO
        ).count()
        rejected_submissions = Submission.query.filter_by(
            dropi_user_id=current_user.id, 
            status=SubmissionStatus.RECHAZADO
        ).count()
        
        # Obtener últimas submissions del usuario
        submissions = Submission.query.filter_by(dropi_user_id=current_user.id).order_by(Submission.timestamp.desc()).limit(10).all()
    
    return render_template('dashboard.html', 
                         total_submissions=total_submissions,
                         pending_submissions=pending_submissions,
                         approved_submissions=approved_submissions,
                         rejected_submissions=rejected_submissions,
                         submissions=submissions)

@main_bp.route('/validacion', methods=['GET', 'POST'])
@login_required
def submit_form():
    """Formulario de validación de proveedores"""
    if request.method == 'GET':
        return render_template('form_validacion.html', 
                             form_structure=FORM_STRUCTURE, 
                             documentos_por_pais=DOCUMENTOS_POR_PAIS,
                             ciudades_por_departamento=CIUDADES_POR_DEPARTAMENTO)

    # Procesar POST
    try:
        # 1. Obtener datos del proveedor del formulario dinámico (primera sección)
        proveedor_nombre = request.form.get('nombre')
        proveedor_tipo = request.form.get('tipo')
        proveedor_identificacion = request.form.get('identificacion')
        proveedor_email = request.form.get('email')
        proveedor_pais = request.form.get('pais')
        
        if not all([proveedor_nombre, proveedor_tipo, proveedor_identificacion, proveedor_email, proveedor_pais]):
            flash('Todos los campos del proveedor son obligatorios.', 'danger')
            return redirect(url_for('main.submit_form'))
        
        # Convertir tipo a enum
        try:
            tipo_enum = ProviderType.NATURAL if proveedor_tipo == "Natural" else ProviderType.JURIDICO
        except:
            flash('Tipo de proveedor inválido.', 'danger')
            return redirect(url_for('main.submit_form'))
        
        timestamp = datetime.utcnow()
        nombre_carpeta_safe = proveedor_nombre.replace(" ", "_").replace("/", "_")
        carpeta_nombre = f"{nombre_carpeta_safe}_{proveedor_identificacion}_{timestamp.strftime('%Y%m%d%H%M%S')}"

        # 2. Crear ID de carpeta para referencia
        folder_id = create_mock_folder()

        # 3. Crear el registro Submission en la BD
        submission = Submission(
            dropi_user_id=current_user.id,
            proveedor_nombre=proveedor_nombre,
            proveedor_tipo=tipo_enum,
            proveedor_identificacion=proveedor_identificacion,
            proveedor_email=proveedor_email,
            proveedor_pais=proveedor_pais,
            timestamp=timestamp,
            drive_folder_id=folder_id, 
            status=SubmissionStatus.PENDIENTE
        )
        db.session.add(submission)
        # Hacer flush para obtener el ID sin hacer commit
        db.session.flush()
        current_app.logger.info(f"Submission creada con ID: {submission.id}")

        # 4. Procesar documentos dinámicos por país (Requisitos legales)
        # Procesar documentos dinámicos basados en el país seleccionado
        if proveedor_pais in DOCUMENTOS_POR_PAIS:
            docs_pais = DOCUMENTOS_POR_PAIS[proveedor_pais]
            current_app.logger.info(f"Procesando documentos dinámicos para país: {proveedor_pais}")
            current_app.logger.info(f"Documentos a procesar: {len(docs_pais)}")
            
            # Procesar cada documento dinámico
            for doc in docs_pais:
                # Generar el nombre del campo como lo hace JavaScript
                country_safe = proveedor_pais.replace(' ', '_').replace('(', '').replace(')', '').replace('.', '').lower()
                field_name = f"doc_{country_safe}_{doc['key']}"
                
                current_app.logger.info(f"Procesando campo: {field_name} - {doc['label']}")
                
                # Buscar archivos para este campo
                file_storages = request.files.getlist(field_name)
                current_app.logger.info(f"Archivos encontrados para {field_name}: {len(file_storages)}")
                
                if file_storages and len(file_storages) > 0:
                    for file_storage in file_storages:
                        if file_storage and file_storage.filename != '':
                            filename = secure_filename(file_storage.filename)
                            current_app.logger.info(f"Procesando archivo: {filename}")
                            
                            # Usar nuevo sistema de almacenamiento
                            file_drive_id = upload_file_with_storage_manager(
                                file_storage, 
                                str(submission.id), 
                                'Requisitos legales', 
                                filename
                            )
                            
                            current_app.logger.info(f"Archivo subido con ID: {file_drive_id}")
                            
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
                            current_app.logger.info(f"FieldResponse agregado para: {field_name}")
                        else:
                            current_app.logger.warning(f"Archivo vacío o sin nombre para campo: {field_name}")
                else:
                    current_app.logger.warning(f"No se encontraron archivos para campo: {field_name}")
        else:
            current_app.logger.warning(f"País {proveedor_pais} no encontrado en DOCUMENTOS_POR_PAIS")

        # 5. Iterar sobre FORM_STRUCTURE para guardar cada campo estático
        for section in FORM_STRUCTURE:
            for field in section['fields']:
                key = field['key']
                label = field['label']
                tipo = field['type']
                file_drive_id = None
                file_name = None
                value_text = None

                if tipo == 'file':
                    # Manejar archivos (simple o múltiple)
                    file_storages = request.files.getlist(key)
                    
                    if file_storages and len(file_storages) > 0:
                        uploaded_files = []
                        
                        for file_storage in file_storages:
                            if file_storage and file_storage.filename != '':
                                filename = secure_filename(file_storage.filename)
                                
                                # Usar nuevo sistema de almacenamiento
                                file_drive_id = upload_file_with_storage_manager(
                                    file_storage,
                                    str(submission.id),
                                    section['section'],
                                    filename
                                )
                                
                                uploaded_files.append({
                                    'file_drive_id': file_drive_id,
                                    'file_name': filename
                                })
                        
                        # Para archivos múltiples, crear un FieldResponse por cada archivo
                        for file_info in uploaded_files:
                            response = FieldResponse(
                                submission_id=submission.id,
                                field_key=key,
                                field_label=label,
                                value_text=None,
                                file_drive_id=file_info['file_drive_id'],
                                file_name=file_info['file_name']
                            )
                            db.session.add(response)
                        
                        # Continuar al siguiente campo
                        continue

                elif tipo == 'checkbox':
                    # Para checkboxes, verificar si está marcado
                    value_text = "Sí" if request.form.get(key) == "true" else "No"

                elif tipo == 'validation':
                    # Campos de validación especial - ya procesados por JavaScript
                    value_text = request.form.get(key)

                elif tipo == 'text':
                    # Para campos de texto largo
                    value_text = request.form.get(key)
                
                elif tipo == 'info':
                    # Campos informativos - no se guardan en BD
                    continue
                
                elif tipo == 'dynamic_documents':
                    # Documentos dinámicos - ya procesados anteriormente
                    continue
                
                elif tipo == 'group_files':
                    # Campos de grupo de archivos - procesar cada subcampo
                    if 'fields' in field:
                        for subfield in field['fields']:
                            subkey = subfield['key']
                            sublabel = subfield['label']
                            subtype = subfield['type']
                            
                            if subtype == 'file':
                                file_storages = request.files.getlist(subkey)
                                if file_storages and len(file_storages) > 0:
                                    for file_storage in file_storages:
                                        if file_storage and file_storage.filename != '':
                                            filename = secure_filename(file_storage.filename)
                                            
                                            # Usar nuevo sistema de almacenamiento
                                            file_drive_id = upload_file_with_storage_manager(
                                                file_storage,
                                                str(submission.id),
                                                section['section'],
                                                filename
                                            )
                                            
                                            # Guardar subcampo en BD
                                            subresponse = FieldResponse(
                                                submission_id=submission.id,
                                                field_key=subkey,
                                                field_label=sublabel,
                                                value_text=None,
                                                file_drive_id=file_drive_id,
                                                file_name=filename
                                            )
                                            db.session.add(subresponse)
                    
                    # Continuar al siguiente campo principal
                    continue
                
                else:
                    # Para campos de texto, email, enum, date
                    value_text = request.form.get(key)

                # Guardar en BD
                response = FieldResponse(
                    submission_id=submission.id,
                    field_key=key,
                    field_label=label,
                    value_text=value_text,
                    file_drive_id=file_drive_id,
                    file_name=file_name
                )
                db.session.add(response)

        db.session.commit()
        flash('Formulario enviado exitosamente. Pronto te informaremos el estado de la validación.', 'success')
        return redirect(url_for('main.dashboard'))

    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error al procesar formulario: {str(e)}")
        flash('Error al procesar el formulario. Por favor, inténtelo nuevamente.', 'danger')
        return redirect(url_for('main.submit_form'))

@main_bp.route('/submission/<int:submission_id>')
@login_required
def view_submission(submission_id):
    """Ver detalles de un envío específico"""
    # Los admins pueden ver cualquier submission, empleados solo las suyas
    if current_user.is_admin:
        submission = Submission.query.get_or_404(submission_id)
    else:
        submission = Submission.query.filter_by(
            id=submission_id, 
            dropi_user_id=current_user.id
        ).first_or_404()
    
    responses = submission.responses
    return render_template('submission_detail.html', submission=submission, responses=responses)

@main_bp.route('/health')
def health_check():
    """Endpoint de health check para monitoreo de producción"""
    try:
        # Verificar conexión a base de datos con una consulta más directa
        from sqlalchemy import text
        result = db.session.execute(text('SELECT 1')).fetchone()
        if result and result[0] == 1:
            db_status = "OK"
        else:
            db_status = "ERROR: No se pudo verificar la conexión"
    except Exception as e:
        current_app.logger.error(f"Health check DB error: {str(e)}")
        return {
            "status": "DOWN",
            "timestamp": datetime.utcnow().isoformat(),
            "error": str(e),
            "version": "1.0.0"
        }, 503
    
    # Verificar estadísticas básicas
    try:
        total_users = DropiUser.query.count()
        total_submissions = Submission.query.count()
        
        health_data = {
            "status": "UP",
            "timestamp": datetime.utcnow().isoformat(),
            "database": db_status,
            "stats": {
                "total_users": total_users,
                "total_submissions": total_submissions
            },
            "version": "1.0.0"
        }
        
        return health_data, 200
        
    except Exception as e:
        current_app.logger.error(f"Health check stats error: {str(e)}")
        return {
            "status": "PARTIAL",
            "timestamp": datetime.utcnow().isoformat(),
            "database": db_status,
            "error": f"Stats error: {str(e)}",
            "version": "1.0.0"
        }, 200

@main_bp.route('/download/<file_id>')
@login_required
def download_file(file_id):
    """Endpoint unificado para descargar archivos (GCS o local)"""
    try:
        if file_id.startswith('gcs://'):
            # Extraer información del path GCS
            path_parts = file_id.replace('gcs://', '').split('/')
            if len(path_parts) >= 3:
                provider_id = path_parts[0]
                section = path_parts[1]
                filename = path_parts[2]
                return download_gcs_file(provider_id, section, filename)
            else:
                flash('ID de archivo GCS inválido.', 'danger')
                return redirect(url_for('main.dashboard'))
        elif file_id.startswith('local_'):
            # Archivo local
            return download_local_file(file_id)
        else:
            flash('Tipo de archivo no soportado.', 'danger')
            return redirect(url_for('main.dashboard'))
            
    except Exception as e:
        current_app.logger.error(f"Error al descargar archivo {file_id}: {str(e)}")
        flash('Error al descargar archivo.', 'danger')
        return redirect(url_for('main.dashboard'))

@main_bp.route('/download/gcs/<provider_id>/<section>/<filename>')
@login_required
def download_gcs_file(provider_id, section, filename):
    """Descargar archivo desde Google Cloud Storage"""
    try:
        from app.storage_compat import get_storage_manager
        from flask import send_file, Response
        import tempfile
        import os
        
        # Obtener Storage Manager
        storage_manager = get_storage_manager()
        
        # Crear ID de archivo GCS
        file_id = f"gcs://{provider_id}/{section}/{filename}"
        
        # Obtener URL de descarga
        download_url = storage_manager.get_download_url(file_id, filename)
        
        if download_url.startswith('http'):
            # Es una URL firmada de GCS
            import requests
            response = requests.get(download_url, stream=True)
            if response.status_code == 200:
                # Crear archivo temporal
                with tempfile.NamedTemporaryFile(delete=False) as temp_file:
                    for chunk in response.iter_content(chunk_size=8192):
                        temp_file.write(chunk)
                    temp_path = temp_file.name
                
                # Enviar archivo
                return send_file(temp_path, as_attachment=True, download_name=filename)
            else:
                flash('Error al descargar archivo desde GCS.', 'danger')
                return redirect(url_for('main.dashboard'))
        else:
            flash('URL de descarga inválida.', 'danger')
            return redirect(url_for('main.dashboard'))
            
    except Exception as e:
        current_app.logger.error(f"Error al descargar archivo GCS {provider_id}/{section}/{filename}: {str(e)}")
        flash('Error al descargar archivo.', 'danger')
        return redirect(url_for('main.dashboard'))

@main_bp.route('/download/local/<file_id>')
@login_required
def download_local_file(file_id):
    """Descargar archivo local (fallback)"""
    try:
        import os
        from flask import send_file
        
        # Buscar archivo en el directorio local
        local_dir = os.path.join(os.getcwd(), 'tmp_uploads', 'local_storage')
        
        for root, dirs, files in os.walk(local_dir):
            for file in files:
                if file_id in file:
                    file_path = os.path.join(root, file)
                    return send_file(file_path, as_attachment=True)
        
        flash('Archivo no encontrado.', 'danger')
        return redirect(url_for('main.dashboard'))
        
    except Exception as e:
        current_app.logger.error(f"Error al descargar archivo local {file_id}: {str(e)}")
        flash('Error al descargar archivo.', 'danger')
        return redirect(url_for('main.dashboard'))