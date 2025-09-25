"""
Servicio de almacenamiento de archivos
Modern file handling with Google Cloud Storage integration
"""

import os
import uuid
from typing import Optional, List, BinaryIO
from datetime import datetime, timedelta
from pathlib import Path

from google.cloud import storage
from google.cloud.exceptions import NotFound
from fastapi import UploadFile, HTTPException

from app.core.config import get_settings

class FileStorageService:
    """Servicio para manejo de archivos en Google Cloud Storage"""
    
    def __init__(self):
        self.settings = get_settings()
        self.client = storage.Client(project=self.settings.gcs_project_id)
        self.bucket = self.client.bucket(self.settings.gcs_bucket_name)
    
    def validate_file(self, file: UploadFile) -> bool:
        """
        Validar archivo subido (tipo, tamaño, etc.)
        """
        # Verificar extensión
        if file.filename:
            file_extension = file.filename.split('.')[-1].lower()
            if file_extension not in self.settings.allowed_extensions:
                raise HTTPException(
                    status_code=400, 
                    detail=f"Tipo de archivo no permitido. Permitidos: {', '.join(self.settings.allowed_extensions)}"
                )
        
        # Verificar tamaño (FastAPI no lee el archivo completo automáticamente)
        # Se verifica durante la subida
        
        return True
    
    def generate_file_path(self, submission_id: int, original_filename: str) -> str:
        """
        Generar ruta única para archivo en GCS
        Formato: submissions/{submission_id}/{timestamp}_{uuid}_{filename}
        """
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        safe_filename = "".join(c for c in original_filename if c.isalnum() or c in "._-")
        
        return f"submissions/{submission_id}/{timestamp}_{unique_id}_{safe_filename}"
    
    async def upload_file(self, file: UploadFile, submission_id: int) -> dict:
        """
        Subir archivo a Google Cloud Storage
        Retorna información del archivo subido
        """
        # Validar archivo
        self.validate_file(file)
        
        # Leer contenido del archivo
        file_content = await file.read()
        
        # Verificar tamaño
        if len(file_content) > self.settings.max_file_size:
            raise HTTPException(
                status_code=400,
                detail=f"Archivo demasiado grande. Máximo: {self.settings.max_file_size / (1024*1024):.1f}MB"
            )
        
        # Generar ruta en GCS
        gcs_path = self.generate_file_path(submission_id, file.filename or "unnamed")
        
        try:
            # Subir a GCS
            blob = self.bucket.blob(gcs_path)
            blob.upload_from_string(
                file_content,
                content_type=file.content_type or 'application/octet-stream'
            )
            
            # Establecer metadatos
            blob.metadata = {
                'original_filename': file.filename or 'unnamed',
                'submission_id': str(submission_id),
                'upload_timestamp': datetime.utcnow().isoformat(),
                'content_type': file.content_type or 'application/octet-stream'
            }
            blob.patch()
            
            return {
                'gcs_path': gcs_path,
                'original_filename': file.filename,
                'size_bytes': len(file_content),
                'content_type': file.content_type,
                'upload_timestamp': datetime.utcnow()
            }
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error subiendo archivo: {str(e)}"
            )
    
    def get_signed_url(self, gcs_path: str, expiration_minutes: Optional[int] = None) -> str:
        """
        Generar URL firmada para descargar archivo
        """
        if not expiration_minutes:
            expiration_minutes = self.settings.gcs_signed_url_expiration // 60
        
        try:
            blob = self.bucket.blob(gcs_path)
            
            # Verificar que el archivo existe
            if not blob.exists():
                raise HTTPException(
                    status_code=404,
                    detail="Archivo no encontrado"
                )
            
            # Generar URL firmada
            signed_url = blob.generate_signed_url(
                expiration=datetime.utcnow() + timedelta(minutes=expiration_minutes),
                method='GET'
            )
            
            return signed_url
            
        except NotFound:
            raise HTTPException(
                status_code=404,
                detail="Archivo no encontrado"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error generando URL de descarga: {str(e)}"
            )
    
    def delete_file(self, gcs_path: str) -> bool:
        """
        Eliminar archivo de GCS
        """
        try:
            blob = self.bucket.blob(gcs_path)
            blob.delete()
            return True
            
        except NotFound:
            # Archivo ya no existe, considerarlo exitoso
            return True
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error eliminando archivo: {str(e)}"
            )
    
    def list_submission_files(self, submission_id: int) -> List[dict]:
        """
        Listar todos los archivos de una submission
        """
        try:
            prefix = f"submissions/{submission_id}/"
            blobs = self.bucket.list_blobs(prefix=prefix)
            
            files = []
            for blob in blobs:
                file_info = {
                    'gcs_path': blob.name,
                    'size_bytes': blob.size,
                    'content_type': blob.content_type,
                    'created': blob.time_created,
                    'updated': blob.updated
                }
                
                # Agregar metadatos si existen
                if blob.metadata:
                    file_info.update(blob.metadata)
                
                files.append(file_info)
            
            return files
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error listando archivos: {str(e)}"
            )
    
    def copy_file(self, source_path: str, dest_path: str) -> bool:
        """
        Copiar archivo dentro de GCS
        """
        try:
            source_blob = self.bucket.blob(source_path)
            dest_blob = self.bucket.blob(dest_path)
            
            dest_blob.rewrite(source_blob)
            return True
            
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error copiando archivo: {str(e)}"
            )
    
    def get_file_info(self, gcs_path: str) -> dict:
        """
        Obtener información de un archivo en GCS
        """
        try:
            blob = self.bucket.blob(gcs_path)
            
            if not blob.exists():
                raise HTTPException(
                    status_code=404,
                    detail="Archivo no encontrado"
                )
            
            # Recargar para obtener metadatos actualizados
            blob.reload()
            
            info = {
                'gcs_path': blob.name,
                'size_bytes': blob.size,
                'content_type': blob.content_type,
                'created': blob.time_created,
                'updated': blob.updated,
                'md5_hash': blob.md5_hash,
                'etag': blob.etag
            }
            
            # Agregar metadatos personalizados
            if blob.metadata:
                info['metadata'] = blob.metadata
            
            return info
            
        except NotFound:
            raise HTTPException(
                status_code=404,
                detail="Archivo no encontrado"
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error obteniendo información del archivo: {str(e)}"
            )

# Global file service instance
_file_service: Optional[FileStorageService] = None

def get_file_service() -> FileStorageService:
    """Get file storage service (singleton pattern)"""
    global _file_service
    if _file_service is None:
        _file_service = FileStorageService()
    return _file_service