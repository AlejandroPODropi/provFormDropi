"""
Submissions API endpoints
CRUD operations for provider validations
"""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlmodel import Session, select, or_, and_, desc, asc, col
from sqlalchemy import func

from app.core.database import get_session
from app.models.submission import (
    Submission, SubmissionCreate, SubmissionUpdate, SubmissionPublic,
    SubmissionWithResponses, SubmissionSummary, SubmissionStatus,
    FieldResponse, FieldResponseCreate, FieldResponsePublic
)
from app.services.storage import get_file_service, FileStorageService
from app.utils.dependencies import ValidatorUser, CurrentUser, DatabaseSession
from app.utils.helpers import (
    generate_submission_code, 
    build_pagination_meta,
    parse_sort_params
)
from app.validators import sanitize_search_input, sanitize_form_input, InputSanitizer

router = APIRouter(prefix="/submissions", tags=["Submissions"])

@router.post("", response_model=SubmissionPublic)
async def create_submission(
    submission_data: SubmissionCreate,
    current_user: ValidatorUser,
    session: DatabaseSession
):
    """
    Crear nueva validación de proveedor
    """
    if current_user.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: usuario sin ID válido"
        )
    
    # Crear la submission
    submission = Submission(
        **submission_data.model_dump(),
        dropi_user_id=current_user.id
    )
    
    session.add(submission)
    session.commit()
    session.refresh(submission)
    
    if submission.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: submission no guardada correctamente"
        )
    
    return SubmissionPublic(
        id=submission.id,
        dropi_user_id=submission.dropi_user_id,
        proveedor_nombre=submission.proveedor_nombre,
        proveedor_tipo=submission.proveedor_tipo,
        proveedor_identificacion=submission.proveedor_identificacion,
        proveedor_email=submission.proveedor_email,
        proveedor_pais=submission.proveedor_pais,
        drive_folder_id=submission.drive_folder_id,
        status=submission.status,
        timestamp=submission.timestamp
    )

@router.get("", response_model=List[SubmissionSummary])
async def get_submissions(
    current_user: CurrentUser,
    session: DatabaseSession,
    skip: int = Query(0, ge=0, description="Número de registros a omitir"),
    limit: int = Query(50, ge=1, le=100, description="Máximo de registros a retornar"),
    status: Optional[SubmissionStatus] = Query(None, description="Filtrar por estado"),
    search: Optional[str] = Query(None, description="Buscar por nombre o identificación"),
    sort: Optional[str] = Query(None, description="Ordenar resultados (ej: 'timestamp:desc')")
):
    """
    Listar validaciones con filtros y paginación
    """
    # Base query
    query = select(Submission)
    
    # Filtros
    filters = []
    
    if status:
        filters.append(Submission.status == status)
    
    if search:
        # Sanitizar término de búsqueda para prevenir inyección SQL
        safe_search = sanitize_search_input(search)
        if safe_search:  # Solo buscar si hay contenido válido después de sanitizar
            search_term = f"%{safe_search}%"
            # Usar funciones SQLAlchemy para búsqueda segura
            filters.append(
                or_(
                    col(Submission.proveedor_nombre).like(search_term),
                    col(Submission.proveedor_identificacion).like(search_term),
                    col(Submission.proveedor_email).like(search_term)
                )
            )
    
    if filters:
        query = query.where(and_(*filters))
    
    # Sorting
    sort_params = parse_sort_params(sort)
    for field, direction in sort_params.items():
        if hasattr(Submission, field):
            from sqlmodel import desc, asc
            column = getattr(Submission, field)
            if direction == 'desc':
                query = query.order_by(desc(column))
            else:
                query = query.order_by(asc(column))
    
    # Default sort by timestamp desc
    if not sort_params:
        from sqlmodel import desc
        query = query.order_by(desc(Submission.timestamp))
    
    # Pagination
    submissions = session.exec(query.offset(skip).limit(limit)).all()
    
    # Convert to summary format
    summaries = []
    for submission in submissions:
        # Count field responses
        responses_count = len(session.exec(
            select(FieldResponse).where(FieldResponse.submission_id == submission.id)
        ).all())
        
        if submission.id is not None:  # Solo incluir submissions válidas
            summaries.append(SubmissionSummary(
                id=submission.id,
                proveedor_nombre=submission.proveedor_nombre,
                proveedor_tipo=submission.proveedor_tipo,
                status=submission.status,
                timestamp=submission.timestamp,
                dropi_user_nombre=submission.dropi_user.nombre if submission.dropi_user else "Unknown",
                responses_count=responses_count
            ))
    
    return summaries

@router.get("/{submission_id}", response_model=SubmissionWithResponses)
async def get_submission(
    submission_id: int,
    current_user: CurrentUser,
    session: DatabaseSession
):
    """
    Obtener validación por ID con todas sus respuestas
    """
    submission = session.get(Submission, submission_id)
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Validación no encontrada"
        )
    
    # Get field responses
    field_responses = session.exec(
        select(FieldResponse).where(FieldResponse.submission_id == submission_id)
    ).all()
    
    response_list = []
    for response in field_responses:
        if response.id is not None:  # Solo incluir respuestas válidas
            response_list.append(FieldResponsePublic(
                id=response.id,
                submission_id=response.submission_id,
                field_key=response.field_key,
                field_label=response.field_label,
                value_text=response.value_text,
                file_drive_id=response.file_drive_id,
                file_name=response.file_name
            ))
    
    if submission.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: submission con datos corruptos"
        )
    
    return SubmissionWithResponses(
        id=submission.id,
        dropi_user_id=submission.dropi_user_id,
        proveedor_nombre=submission.proveedor_nombre,
        proveedor_tipo=submission.proveedor_tipo,
        proveedor_identificacion=submission.proveedor_identificacion,
        proveedor_email=submission.proveedor_email,
        proveedor_pais=submission.proveedor_pais,
        drive_folder_id=submission.drive_folder_id,
        status=submission.status,
        timestamp=submission.timestamp,
        field_responses=response_list
    )

@router.put("/{submission_id}", response_model=SubmissionPublic)
async def update_submission(
    submission_id: int,
    submission_update: SubmissionUpdate,
    current_user: ValidatorUser,
    session: DatabaseSession
):
    """
    Actualizar validación
    """
    submission = session.get(Submission, submission_id)
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Validación no encontrada"
        )
    
    # Update fields
    update_data = submission_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(submission, field):
            setattr(submission, field, value)
    
    session.add(submission)
    session.commit()
    session.refresh(submission)
    
    if submission.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: submission sin ID válido"
        )
    
    return SubmissionPublic(
        id=submission.id,
        dropi_user_id=submission.dropi_user_id,
        proveedor_nombre=submission.proveedor_nombre,
        proveedor_tipo=submission.proveedor_tipo,
        proveedor_identificacion=submission.proveedor_identificacion,
        proveedor_email=submission.proveedor_email,
        proveedor_pais=submission.proveedor_pais,
        drive_folder_id=submission.drive_folder_id,
        status=submission.status,
        timestamp=submission.timestamp
    )

@router.delete("/{submission_id}")
async def delete_submission(
    submission_id: int,
    current_user: ValidatorUser,
    session: DatabaseSession
):
    """
    Eliminar validación (solo si está en estado PENDIENTE)
    """
    submission = session.get(Submission, submission_id)
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Validación no encontrada"
        )
    
    # Solo permitir eliminar si está pendiente
    if submission.status != SubmissionStatus.PENDIENTE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo se pueden eliminar validaciones en estado pendiente"
        )
    
    # Delete field responses first
    field_responses = session.exec(
        select(FieldResponse).where(FieldResponse.submission_id == submission_id)
    ).all()
    
    for response in field_responses:
        session.delete(response)
    
    session.delete(submission)
    session.commit()
    
    return {"message": f"Validación {submission_id} eliminada exitosamente"}

# Field Response endpoints
@router.post("/{submission_id}/responses", response_model=FieldResponsePublic)
async def create_field_response(
    submission_id: int,
    response_data: FieldResponseCreate,
    current_user: ValidatorUser,
    session: DatabaseSession
):
    """
    Crear respuesta de campo para una validación
    """
    # Verify submission exists
    submission = session.get(Submission, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Validación no encontrada"
        )
    
    # Create response
    field_response = FieldResponse(
        **response_data.model_dump(),
        submission_id=submission_id
    )
    
    session.add(field_response)
    session.commit()
    session.refresh(field_response)
    
    if field_response.id is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error del sistema: respuesta no guardada correctamente"
        )
    
    return FieldResponsePublic(
        id=field_response.id,
        submission_id=field_response.submission_id,
        field_key=field_response.field_key,
        field_label=field_response.field_label,
        value_text=field_response.value_text,
        file_drive_id=field_response.file_drive_id,
        file_name=field_response.file_name
    )

@router.get("/{submission_id}/responses", response_model=List[FieldResponsePublic])
async def get_submission_responses(
    submission_id: int,
    current_user: CurrentUser,
    session: DatabaseSession
):
    """
    Obtener todas las respuestas de una validación
    """
    # Verify submission exists
    submission = session.get(Submission, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Validación no encontrada"
        )
    
    responses = session.exec(
        select(FieldResponse).where(FieldResponse.submission_id == submission_id)
    ).all()
    
    response_list = []
    for response in responses:
        if response.id is not None:  # Solo incluir respuestas válidas
            response_list.append(FieldResponsePublic(
                id=response.id,
                submission_id=response.submission_id,
                field_key=response.field_key,
                field_label=response.field_label,
                value_text=response.value_text,
                file_drive_id=response.file_drive_id,
                file_name=response.file_name
            ))
    
    return response_list

@router.post("/{submission_id}/upload")
async def upload_file_to_submission(
    submission_id: int,
    field_key: str,
    field_label: str,
    current_user: ValidatorUser,
    session: DatabaseSession,
    file: UploadFile = File(...),
    file_service: FileStorageService = Depends(get_file_service)
):
    """
    Subir archivo para una validación específica
    """
    # Validar archivo antes del procesamiento
    file_validation = await InputSanitizer.validate_file_upload(file)
    
    # Sanitizar metadatos de entrada
    safe_field_key = sanitize_form_input(field_key, 100)
    safe_field_label = sanitize_form_input(field_label, 200)
    
    # Verify submission exists
    submission = session.get(Submission, submission_id)
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Validación no encontrada"
        )
    
    # Upload file usando el nombre sanitizado
    file_info = await file_service.upload_file(file, submission_id)
    
    # Create or update field response
    existing_response = session.exec(
        select(FieldResponse).where(
            and_(
                FieldResponse.submission_id == submission_id,
                FieldResponse.field_key == field_key
            )
        )
    ).first()
    
    if existing_response:
        # Update existing response
        existing_response.file_drive_id = file_info['gcs_path']
        existing_response.file_name = file_info['original_filename']
        session.add(existing_response)
        session.commit()
        session.refresh(existing_response)
        
        return {
            "message": "Archivo actualizado exitosamente",
            "field_response_id": existing_response.id,
            "file_info": file_info
        }
    else:
        # Create new response
        field_response = FieldResponse(
            submission_id=submission_id,
            field_key=field_key,
            field_label=field_label,
            file_drive_id=file_info['gcs_path'],
            file_name=file_info['original_filename']
        )
        
        session.add(field_response)
        session.commit()
        session.refresh(field_response)
        
        return {
            "message": "Archivo subido exitosamente",
            "field_response_id": field_response.id,
            "file_info": file_info
        }