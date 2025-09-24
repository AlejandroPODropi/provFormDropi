from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.models import Submission, SubmissionStatus, DropiUser, FieldResponse
from app.forms_structure import FORM_STRUCTURE, DOCUMENTOS_POR_PAIS, CIUDADES_POR_DEPARTAMENTO
from werkzeug.utils import secure_filename
import os
from datetime import datetime

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# Directorio temporal para guardar archivos antes de subirlos a Drive
TMP_UPLOAD_FOLDER = os.path.join(os.getcwd(), 'tmp_uploads')
os.makedirs(TMP_UPLOAD_FOLDER, exist_ok=True)

# Decorador para verificar rol admin
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('Acceso denegado. Se requieren permisos de administrador.', 'danger')
            return redirect(url_for('main.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/submissions')
@login_required
@admin_required
def list_submissions():
    """Lista todos los envíos de validación con filtros"""
    from datetime import datetime
    
    page = request.args.get('page', 1, type=int)
    per_page = 20
    
    # Obtener parámetros de filtro
    status_filter = request.args.get('status')
    proveedor_filter = request.args.get('proveedor')
    fecha_desde = request.args.get('fecha_desde')
    fecha_hasta = request.args.get('fecha_hasta')
    empleado_filter = request.args.get('empleado')
    
    # Construir query base
    query = Submission.query
    
    # Aplicar filtros
    if status_filter:
        query = query.filter(Submission.status == SubmissionStatus[status_filter.upper()])
    
    if proveedor_filter:
        query = query.filter(Submission.proveedor_nombre.ilike(f'%{proveedor_filter}%'))
    
    if empleado_filter:
        query = query.join(Submission.dropi_user).filter(
            DropiUser.nombre.ilike(f'%{empleado_filter}%')
        )
    
    if fecha_desde:
        try:
            fecha_desde_dt = datetime.strptime(fecha_desde, '%Y-%m-%d')
            query = query.filter(Submission.timestamp >= fecha_desde_dt)
        except ValueError:
            pass
    
    if fecha_hasta:
        try:
            fecha_hasta_dt = datetime.strptime(fecha_hasta, '%Y-%m-%d')
            # Agregar 23:59:59 para incluir todo el día
            from datetime import timedelta
            fecha_hasta_dt = fecha_hasta_dt + timedelta(days=1) - timedelta(seconds=1)
            query = query.filter(Submission.timestamp <= fecha_hasta_dt)
        except ValueError:
            pass
    
    # Ordenar y paginar
    submissions = query.order_by(Submission.timestamp.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    # Obtener lista de empleados para el filtro
    from app.models import DropiUser
    empleados = DropiUser.query.order_by(DropiUser.nombre).all()
    
    return render_template('admin/submissions.html', submissions=submissions, empleados=empleados)

@admin_bp.route('/submission/<int:submission_id>')
@login_required
@admin_required
def view_submission(submission_id):
    """Ver detalles de un envío específico"""
    submission = Submission.query.get_or_404(submission_id)
    responses = submission.responses
    return render_template('admin/submission_detail.html',
                           submission=submission, responses=responses)

@admin_bp.route('/submission/<int:submission_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_submission(submission_id):
    """Editar una validación existente"""
    submission = Submission.query.get_or_404(submission_id)
    
    if request.method == 'GET':
        # Obtener las respuestas actuales organizadas por campo
        current_responses = {}
        for response in submission.responses:
            current_responses[response.field_key] = {
                'value_text': response.value_text,
                'file_name': response.file_name,
                'file_drive_id': response.file_drive_id
            }
        
        return render_template('admin/edit_submission.html',
                               submission=submission,
                               form_structure=FORM_STRUCTURE,
                               documentos_por_pais=DOCUMENTOS_POR_PAIS,
                               ciudades_por_departamento=CIUDADES_POR_DEPARTAMENTO,
                               current_responses=current_responses)
    
    # Procesar POST - Actualizar la validación
    try:
        # 1. Actualizar datos básicos del proveedor
        proveedor_nombre = request.form.get('nombre')
        proveedor_tipo = request.form.get('tipo')
        proveedor_identificacion = request.form.get('identificacion')
        proveedor_email = request.form.get('email')
        proveedor_pais = request.form.get('pais')
        
        # Actualizar datos básicos (sin validación obligatoria)
        if proveedor_nombre:
            submission.proveedor_nombre = proveedor_nombre
        if proveedor_tipo:
            submission.proveedor_tipo = proveedor_tipo
        if proveedor_identificacion:
            submission.proveedor_identificacion = proveedor_identificacion
        if proveedor_email:
            submission.proveedor_email = proveedor_email
        if proveedor_pais:
            submission.proveedor_pais = proveedor_pais
        
        # 2. Eliminar todas las respuestas existentes
        FieldResponse.query.filter_by(submission_id=submission.id).delete()
        
        # 3. Procesar documentos dinámicos por país
        if proveedor_pais in DOCUMENTOS_POR_PAIS:
            docs_pais = DOCUMENTOS_POR_PAIS[proveedor_pais]
            
            for doc in docs_pais:
                country_safe = proveedor_pais.replace(' ', '_').replace('(', '').replace(')', '').replace('.', '').lower()
                field_name = f"doc_{country_safe}_{doc['key']}"
                
                # Buscar archivos para este campo
                file_storages = request.files.getlist(field_name)
                
                if file_storages and len(file_storages) > 0:
                    for file_storage in file_storages:
                        if file_storage and file_storage.filename != '':
                            filename = secure_filename(file_storage.filename)
                            tmp_path = os.path.join(TMP_UPLOAD_FOLDER, filename)
                            file_storage.save(tmp_path)
                            
                            # Por ahora, usar un ID simulado para archivos
                            file_drive_id = f"mock_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
                            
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
        
        # 4. Procesar campos estáticos del formulario
        for section in FORM_STRUCTURE:
            for field in section['fields']:
                key = field['key']
                label = field['label']
                tipo = field['type']
                file_drive_id = None
                file_name = None
                value_text = None

                if tipo == 'file':
                    # Manejar archivos
                    file_storages = request.files.getlist(key)
                    
                    if file_storages and len(file_storages) > 0:
                        for file_storage in file_storages:
                            if file_storage and file_storage.filename != '':
                                filename = secure_filename(file_storage.filename)
                                tmp_path = os.path.join(TMP_UPLOAD_FOLDER, filename)
                                file_storage.save(tmp_path)
                                
                                # ID simulado para archivos
                                file_drive_id = f"mock_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}_{filename}"
                                
                                response = FieldResponse(
                                    submission_id=submission.id,
                                    field_key=key,
                                    field_label=label,
                                    value_text=None,
                                    file_drive_id=file_drive_id,
                                    file_name=filename
                                )
                                db.session.add(response)
                        continue

                elif tipo == 'checkbox':
                    # Para checkboxes
                    value_text = "Sí" if request.form.get(key) == "true" else "No"

                elif tipo == 'validation':
                    # Campos de validación
                    value_text = request.form.get(key)

                elif tipo == 'text':
                    # Para campos de texto largo
                    value_text = request.form.get(key)
                
                elif tipo == 'info':
                    # Campos informativos - no se guardan
                    continue
                
                elif tipo == 'dynamic_documents':
                    # Documentos dinámicos - ya procesados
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

        # 5. Guardar cambios
        db.session.commit()
        
        flash('✅ Validación actualizada exitosamente.', 'success')
        return redirect(url_for('admin.view_submission', submission_id=submission_id))

    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error al editar validación: {str(e)}")
        flash('❌ Error al actualizar la validación. Por favor, inténtelo nuevamente.', 'danger')
        return redirect(url_for('admin.edit_submission', submission_id=submission_id))

@admin_bp.route('/submission/<int:submission_id>/status', methods=['POST'])
@login_required
@admin_required
def change_status(submission_id):
    """Cambiar el estado de un envío"""
    submission = Submission.query.get_or_404(submission_id)
    new_status = request.form.get('new_status')
    
    if new_status == 'aprobado':
        submission.status = SubmissionStatus.APROBADO
    elif new_status == 'rechazado':
        submission.status = SubmissionStatus.RECHAZADO
    elif new_status == 'pendiente':
        submission.status = SubmissionStatus.PENDIENTE
    else:
        flash('Estado inválido.', 'danger')
        return redirect(url_for('admin.view_submission', submission_id=submission_id))
    
    db.session.commit()
    flash(f'Estado cambiado a: {submission.status.value}', 'success')
    return redirect(url_for('admin.view_submission', submission_id=submission_id))

@admin_bp.route('/submission/<int:submission_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_submission(submission_id):
    """Eliminar una validación completa"""
    submission = Submission.query.get_or_404(submission_id)
    
    try:
        # Obtener información para el log
        proveedor_nombre = submission.proveedor_nombre
        proveedor_identificacion = submission.proveedor_identificacion
        empleado_nombre = submission.dropi_user.nombre if submission.dropi_user else "Desconocido"
        
        # Eliminar todas las respuestas asociadas primero
        FieldResponse.query.filter_by(submission_id=submission.id).delete()
        
        # Eliminar la validación
        db.session.delete(submission)
        db.session.commit()
        
        # Log de la eliminación
        current_app.logger.info(
            f"Validación eliminada - ID: {submission_id}, "
            f"Proveedor: {proveedor_nombre} ({proveedor_identificacion}), "
            f"Empleado: {empleado_nombre}, "
            f"Eliminado por: {current_user.email}"
        )
        
        flash(f'✅ Validación de "{proveedor_nombre}" eliminada exitosamente.', 'success')
        return redirect(url_for('admin.list_submissions'))
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error al eliminar validación {submission_id}: {str(e)}")
        flash('❌ Error al eliminar la validación. Por favor, inténtelo nuevamente.', 'danger')
        return redirect(url_for('admin.view_submission', submission_id=submission_id))

@admin_bp.route('/submission/<int:submission_id>/confirm-delete')
@login_required
@admin_required
def confirm_delete_submission(submission_id):
    """Página de confirmación para eliminar una validación"""
    submission = Submission.query.get_or_404(submission_id)
    return render_template('admin/confirm_delete.html', submission=submission)

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Dashboard principal de administración"""
    from sqlalchemy import func
    
    # Estadísticas generales
    total_submissions = Submission.query.count()
    pending_submissions = Submission.query.filter_by(status=SubmissionStatus.PENDIENTE).count()
    approved_submissions = Submission.query.filter_by(status=SubmissionStatus.APROBADO).count()
    rejected_submissions = Submission.query.filter_by(status=SubmissionStatus.RECHAZADO).count()
    
    # Estadísticas por empleado
    empleados_stats = db.session.query(
        DropiUser.nombre,
        DropiUser.email,
        func.count(Submission.id).label('total_validaciones')
    ).join(Submission).group_by(DropiUser.id).order_by(func.count(Submission.id).desc()).all()
    
    # Validaciones recientes
    recent_submissions = Submission.query.order_by(Submission.timestamp.desc()).limit(10).all()
    
    # Proveedores únicos validados
    proveedores_unicos = db.session.query(func.count(func.distinct(Submission.proveedor_identificacion))).scalar()
    
    stats = {
        'total': total_submissions,
        'pending': pending_submissions,
        'approved': approved_submissions,
        'rejected': rejected_submissions,
        'proveedores_unicos': proveedores_unicos
    }
    
    return render_template('admin/dashboard.html', 
                         stats=stats, 
                         recent_submissions=recent_submissions,
                         empleados_stats=empleados_stats) 