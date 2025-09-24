"""
Módulo de almacenamiento para Google Cloud Storage
Reemplaza la funcionalidad de Google Drive API
"""

import os
import logging
from datetime import datetime, timedelta
from typing import Optional, BinaryIO
from google.cloud import storage
from google.cloud.exceptions import NotFound
from werkzeug.datastructures import FileStorage

logger = logging.getLogger(__name__)

class GCSStorage:
    """Clase para manejar operaciones de Google Cloud Storage"""
    
    def __init__(self, bucket_name: Optional[str] = None):
        """
        Inicializar cliente de GCS
        
        Args:
            bucket_name: Nombre del bucket. Si no se proporciona, se usa la variable de entorno
        """
        self.bucket_name = bucket_name or os.environ.get('GCS_BUCKET_NAME', 'dropi-validaciones-dev')
        
        try:
            # Inicializar cliente de GCS
            # En desarrollo local, usar credenciales por defecto
            # En producción, usar Service Account
            self.client = storage.Client()
            self.bucket = self.client.bucket(self.bucket_name)
            
            # Verificar que el bucket existe
            if not self.bucket.exists():
                logger.warning(f"Bucket {self.bucket_name} no existe. Creando...")
                self.bucket.create()
                logger.info(f"Bucket {self.bucket_name} creado exitosamente")
            
            logger.info(f"GCS Storage inicializado con bucket: {self.bucket_name}")
            
        except Exception as e:
            logger.error(f"Error al inicializar GCS Storage: {str(e)}")
            raise
    
    def upload_file(self, file_stream: FileStorage, provider_id: str, section: str, filename: str) -> str:
        """
        Subir archivo a GCS
        
        Args:
            file_stream: Stream del archivo a subir
            provider_id: ID del proveedor
            section: Sección del formulario (ej: 'Requisitos legales', 'Documentos comerciales')
            filename: Nombre del archivo
            
        Returns:
            str: URL firmada para descarga del archivo
        """
        try:
            # Crear ruta del blob: providers/{provider_id}/{section}/{filename}
            blob_path = f"providers/{provider_id}/{section}/{filename}"
            blob = self.bucket.blob(blob_path)
            
            # Configurar metadata
            blob.metadata = {
                'provider_id': provider_id,
                'section': section,
                'uploaded_at': datetime.utcnow().isoformat(),
                'original_filename': filename
            }
            
            # Subir archivo
            blob.upload_from_file(
                file_stream,
                content_type=file_stream.content_type
            )
            
            logger.info(f"Archivo subido exitosamente: {blob_path}")
            
            # Generar URL firmada para descarga (válida por 1 hora)
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(hours=1),
                method="GET"
            )
            
            return signed_url
            
        except Exception as e:
            logger.error(f"Error al subir archivo {filename}: {str(e)}")
            raise
    
    def upload_file_from_path(self, file_path: str, provider_id: str, section: str, filename: str) -> str:
        """
        Subir archivo desde una ruta local
        
        Args:
            file_path: Ruta local del archivo
            provider_id: ID del proveedor
            section: Sección del formulario
            filename: Nombre del archivo
            
        Returns:
            str: URL firmada para descarga del archivo
        """
        try:
            blob_path = f"providers/{provider_id}/{section}/{filename}"
            blob = self.bucket.blob(blob_path)
            
            # Configurar metadata
            blob.metadata = {
                'provider_id': provider_id,
                'section': section,
                'uploaded_at': datetime.utcnow().isoformat(),
                'original_filename': filename
            }
            
            # Subir archivo
            blob.upload_from_filename(file_path)
            
            logger.info(f"Archivo subido desde ruta: {blob_path}")
            
            # Generar URL firmada
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(hours=1),
                method="GET"
            )
            
            return signed_url
            
        except Exception as e:
            logger.error(f"Error al subir archivo desde ruta {file_path}: {str(e)}")
            raise
    
    def get_download_url(self, provider_id: str, section: str, filename: str, expiration_hours: int = 1) -> str:
        """
        Generar URL de descarga para un archivo existente
        
        Args:
            provider_id: ID del proveedor
            section: Sección del formulario
            filename: Nombre del archivo
            expiration_hours: Horas de validez de la URL
            
        Returns:
            str: URL firmada para descarga
        """
        try:
            blob_path = f"providers/{provider_id}/{section}/{filename}"
            blob = self.bucket.blob(blob_path)
            
            if not blob.exists():
                raise FileNotFoundError(f"Archivo no encontrado: {blob_path}")
            
            signed_url = blob.generate_signed_url(
                version="v4",
                expiration=timedelta(hours=expiration_hours),
                method="GET"
            )
            
            return signed_url
            
        except Exception as e:
            logger.error(f"Error al generar URL de descarga para {blob_path}: {str(e)}")
            raise
    
    def delete_file(self, provider_id: str, section: str, filename: str) -> bool:
        """
        Eliminar archivo de GCS
        
        Args:
            provider_id: ID del proveedor
            section: Sección del formulario
            filename: Nombre del archivo
            
        Returns:
            bool: True si se eliminó exitosamente
        """
        try:
            blob_path = f"providers/{provider_id}/{section}/{filename}"
            blob = self.bucket.blob(blob_path)
            
            if blob.exists():
                blob.delete()
                logger.info(f"Archivo eliminado: {blob_path}")
                return True
            else:
                logger.warning(f"Archivo no encontrado para eliminar: {blob_path}")
                return False
                
        except Exception as e:
            logger.error(f"Error al eliminar archivo {blob_path}: {str(e)}")
            raise
    
    def list_provider_files(self, provider_id: str) -> list:
        """
        Listar todos los archivos de un proveedor
        
        Args:
            provider_id: ID del proveedor
            
        Returns:
            list: Lista de archivos con metadata
        """
        try:
            prefix = f"providers/{provider_id}/"
            blobs = self.client.list_blobs(self.bucket_name, prefix=prefix)
            
            files = []
            for blob in blobs:
                if not blob.name.endswith('/'):  # Excluir directorios
                    # Extraer información del path
                    path_parts = blob.name.split('/')
                    if len(path_parts) >= 4:
                        section = path_parts[2]
                        filename = path_parts[3]
                        
                        files.append({
                            'name': filename,
                            'section': section,
                            'path': blob.name,
                            'size': blob.size,
                            'created': blob.time_created,
                            'updated': blob.updated,
                            'metadata': blob.metadata or {}
                        })
            
            return files
            
        except Exception as e:
            logger.error(f"Error al listar archivos del proveedor {provider_id}: {str(e)}")
            raise
    
    def file_exists(self, provider_id: str, section: str, filename: str) -> bool:
        """
        Verificar si un archivo existe
        
        Args:
            provider_id: ID del proveedor
            section: Sección del formulario
            filename: Nombre del archivo
            
        Returns:
            bool: True si el archivo existe
        """
        try:
            blob_path = f"providers/{provider_id}/{section}/{filename}"
            blob = self.bucket.blob(blob_path)
            return blob.exists()
            
        except Exception as e:
            logger.error(f"Error al verificar existencia de archivo {blob_path}: {str(e)}")
            return False

# Instancia global para usar en la aplicación
gcs_storage = None

def get_gcs_storage() -> GCSStorage:
    """
    Obtener instancia global de GCS Storage
    
    Returns:
        GCSStorage: Instancia configurada
    """
    global gcs_storage
    if gcs_storage is None:
        gcs_storage = GCSStorage()
    return gcs_storage

def init_gcs_storage(bucket_name: Optional[str] = None):
    """
    Inicializar GCS Storage con configuración específica
    
    Args:
        bucket_name: Nombre del bucket (opcional)
    """
    global gcs_storage
    gcs_storage = GCSStorage(bucket_name) 