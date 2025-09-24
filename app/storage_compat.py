"""
Módulo de almacenamiento simplificado para Google Cloud Storage
Solo usa GCS como sistema principal con fallback a almacenamiento local
"""

import os
import logging
from typing import Optional
from werkzeug.datastructures import FileStorage
from .storage import GCSStorage, get_gcs_storage

logger = logging.getLogger(__name__)

class StorageManager:
    """
    Gestor de almacenamiento simplificado que solo usa GCS y almacenamiento local
    """
    
    def __init__(self, use_gcs: bool = True):
        """
        Inicializar gestor de almacenamiento
        
        Args:
            use_gcs: Si usar Google Cloud Storage como sistema principal
        """
        self.use_gcs = use_gcs
        self.gcs_storage = None
        
        if self.use_gcs:
            try:
                self.gcs_storage = get_gcs_storage()
                logger.info("GCS Storage inicializado correctamente")
            except Exception as e:
                logger.error(f"Error al inicializar GCS Storage: {str(e)}")
                self.use_gcs = False
        
        logger.info(f"Storage Manager configurado - GCS: {self.use_gcs}")
    
    def upload_file(self, file_stream: FileStorage, provider_id: str, section: str, filename: str) -> dict:
        """
        Subir archivo usando GCS o almacenamiento local
        
        Args:
            file_stream: Stream del archivo
            provider_id: ID del proveedor
            section: Sección del formulario
            filename: Nombre del archivo
            
        Returns:
            dict: Información del archivo subido
        """
        result = {
            'success': False,
            'storage_type': None,
            'file_id': None,
            'download_url': None,
            'error': None
        }
        
        # Intentar con GCS primero
        if self.use_gcs and self.gcs_storage:
            try:
                # Subir archivo a GCS sin generar URL firmada
                blob_path = f"providers/{provider_id}/{section}/{filename}"
                blob = self.gcs_storage.bucket.blob(blob_path)
                
                # Configurar metadata
                from datetime import datetime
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
                
                # Generar ID y URL de descarga usando URL pública directa
                file_id = f"gcs://{provider_id}/{section}/{filename}"
                bucket_name = os.environ.get('GCS_BUCKET_NAME', 'dropi-validaciones-prod')
                download_url = f"https://storage.googleapis.com/{bucket_name}/providers/{provider_id}/{section}/{filename}"
                
                result.update({
                    'success': True,
                    'storage_type': 'gcs',
                    'file_id': file_id,
                    'download_url': download_url
                })
                logger.info(f"Archivo subido a GCS: {filename}")
                return result
            except Exception as e:
                logger.error(f"Error al subir a GCS: {str(e)}")
                result['error'] = f"GCS error: {str(e)}"
        
        # Fallback a almacenamiento local
        try:
            local_result = self._upload_to_local(file_stream, provider_id, section, filename)
            result.update({
                'success': True,
                'storage_type': 'local',
                'file_id': local_result['file_id'],
                'download_url': local_result['download_url']
            })
            logger.warning(f"Archivo guardado localmente (fallback): {filename}")
            return result
        except Exception as e:
            logger.error(f"Error al guardar localmente: {str(e)}")
            result['error'] = f"Local error: {str(e)}"
            return result
    
    def _upload_to_local(self, file_stream: FileStorage, provider_id: str, section: str, filename: str) -> dict:
        """Guardar archivo localmente (fallback)"""
        import os
        import uuid
        from datetime import datetime
        
        # Crear directorio local
        local_dir = os.path.join(os.getcwd(), 'tmp_uploads', 'local_storage', provider_id, section)
        os.makedirs(local_dir, exist_ok=True)
        
        # Guardar archivo
        file_path = os.path.join(local_dir, filename)
        file_stream.save(file_path)
        
        # Generar ID único
        file_id = f"local_{uuid.uuid4().hex}"
        
        # URL simulada para descarga
        download_url = f"/download/local/{file_id}"
        
        return {
            'success': True,
            'file_id': file_id,
            'download_url': download_url,
            'local_path': file_path
        }
    
    def get_download_url(self, file_id: str, filename: str = None) -> str:
        """
        Obtener URL de descarga para un archivo
        
        Args:
            file_id: ID del archivo (puede ser GCS path o local ID)
            filename: Nombre del archivo (opcional)
            
        Returns:
            str: URL de descarga
        """
        # Detectar tipo de almacenamiento por el ID
        if file_id.startswith('gcs://'):
            # GCS path - usar URL pública directa
            path_parts = file_id.replace('gcs://', '').split('/')
            if len(path_parts) >= 3:
                provider_id = path_parts[0]
                section = path_parts[1]
                filename = path_parts[2] if not filename else filename
                # Usar URL pública directa de GCS
                bucket_name = os.environ.get('GCS_BUCKET_NAME', 'dropi-validaciones-prod')
                return f"https://storage.googleapis.com/{bucket_name}/providers/{provider_id}/{section}/{filename}"
        
        elif file_id.startswith('local_'):
            # Archivo local - usar endpoint de descarga
            return f"/download/local/{file_id}"
        
        # Fallback - usar endpoint unificado
        return f"/download/{file_id}"
    
    def delete_file(self, file_id: str, filename: str = None) -> bool:
        """
        Eliminar archivo
        
        Args:
            file_id: ID del archivo
            filename: Nombre del archivo (opcional)
            
        Returns:
            bool: True si se eliminó exitosamente
        """
        if file_id.startswith('gcs://'):
            if self.use_gcs and self.gcs_storage:
                try:
                    path_parts = file_id.replace('gcs://', '').split('/')
                    if len(path_parts) >= 3:
                        provider_id = path_parts[0]
                        section = path_parts[1]
                        filename = path_parts[2] if not filename else filename
                        return self.gcs_storage.delete_file(provider_id, section, filename)
                except Exception as e:
                    logger.error(f"Error al eliminar de GCS: {str(e)}")
        
        elif file_id.startswith('local_'):
            # Eliminar archivo local
            try:
                import os
                local_dir = os.path.join(os.getcwd(), 'tmp_uploads', 'local_storage')
                # Buscar y eliminar archivo
                for root, dirs, files in os.walk(local_dir):
                    for file in files:
                        if file_id in file:
                            os.remove(os.path.join(root, file))
                            return True
            except Exception as e:
                logger.error(f"Error al eliminar archivo local: {str(e)}")
        
        return False

# Instancia global
storage_manager = None

def get_storage_manager() -> StorageManager:
    """Obtener instancia global del Storage Manager"""
    global storage_manager
    if storage_manager is None:
        # Configurar según variables de entorno
        use_gcs = os.environ.get('USE_GCS', 'true').lower() == 'true'
        storage_manager = StorageManager(use_gcs=use_gcs)
    return storage_manager 