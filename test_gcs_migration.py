#!/usr/bin/env python3
"""
Script de prueba para verificar la migración a Google Cloud Storage
"""

import os
import sys
import tempfile
from io import BytesIO

# Agregar el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gcs_storage():
    """Probar el módulo de GCS Storage"""
    print("🧪 Probando módulo de GCS Storage...")
    
    try:
        from app.storage import GCSStorage, get_gcs_storage
        
        # Probar inicialización
        print("  ✓ Importando módulo GCS Storage")
        
        # Probar obtención de instancia
        storage = get_gcs_storage()
        print(f"  ✓ Instancia GCS creada con bucket: {storage.bucket_name}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error al probar GCS Storage: {str(e)}")
        return False

def test_storage_manager():
    """Probar el Storage Manager simplificado"""
    print("🧪 Probando Storage Manager...")
    
    try:
        from app.storage_compat import get_storage_manager
        
        # Probar inicialización
        manager = get_storage_manager()
        print(f"  ✓ Storage Manager inicializado")
        print(f"    - GCS habilitado: {manager.use_gcs}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error al probar Storage Manager: {str(e)}")
        return False

def test_file_upload_simulation():
    """Simular subida de archivo"""
    print("🧪 Simulando subida de archivo...")
    
    try:
        from app.storage_compat import get_storage_manager
        from werkzeug.datastructures import FileStorage
        
        # Crear archivo de prueba
        test_content = b"This is a test file for GCS migration"
        test_file = BytesIO(test_content)
        
        # Crear FileStorage
        file_storage = FileStorage(
            stream=test_file,
            filename="test_file.txt",
            content_type="text/plain"
        )
        
        # Probar subida
        manager = get_storage_manager()
        result = manager.upload_file(
            file_storage, 
            "test_provider_123", 
            "test_section", 
            "test_file.txt"
        )
        
        print(f"  ✓ Subida simulada exitosa")
        print(f"    - Tipo de almacenamiento: {result['storage_type']}")
        print(f"    - ID del archivo: {result['file_id']}")
        print(f"    - URL de descarga: {result['download_url']}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error al simular subida: {str(e)}")
        return False

def test_configuration():
    """Verificar configuración"""
    print("🧪 Verificando configuración...")
    
    try:
        from app.config import Config
        
        config = Config()
        
        print(f"  ✓ Configuración cargada")
        print(f"    - GCS Bucket: {config.GCS_BUCKET_NAME}")
        print(f"    - GCS Project ID: {config.GCS_PROJECT_ID}")
        print(f"    - Usar URLs firmadas: {config.GCS_USE_SIGNED_URLS}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error al verificar configuración: {str(e)}")
        return False

def test_environment_variables():
    """Verificar variables de entorno"""
    print("🧪 Verificando variables de entorno...")
    
    required_vars = [
        'GCS_BUCKET_NAME',
        'GCS_PROJECT_ID',
        'USE_GCS'
    ]
    
    missing_vars = []
    
    for var in required_vars:
        value = os.environ.get(var)
        if value:
            print(f"  ✓ {var}: {value}")
        else:
            print(f"  ⚠ {var}: No definida (usando valor por defecto)")
            missing_vars.append(var)
    
    if missing_vars:
        print(f"  ⚠ Variables faltantes: {', '.join(missing_vars)}")
        print("  💡 Considera definir estas variables en tu archivo .env")
    
    return True

def main():
    """Función principal de pruebas"""
    print("🚀 Iniciando pruebas de migración a Google Cloud Storage")
    print("=" * 60)
    
    tests = [
        ("Variables de entorno", test_environment_variables),
        ("Configuración", test_configuration),
        ("GCS Storage", test_gcs_storage),
        ("Storage Manager", test_storage_manager),
        ("Simulación de subida", test_file_upload_simulation),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 {test_name}")
        print("-" * 40)
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"  ✗ Error inesperado: {str(e)}")
            results.append((test_name, False))
    
    # Resumen
    print("\n" + "=" * 60)
    print("📊 RESUMEN DE PRUEBAS")
    print("=" * 60)
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASÓ" if success else "❌ FALLÓ"
        print(f"{status} {test_name}")
    
    print(f"\n🎯 Resultado: {passed}/{total} pruebas pasaron")
    
    if passed == total:
        print("🎉 ¡Todas las pruebas pasaron! La migración está lista.")
        print("\n📝 Próximos pasos:")
        print("1. Configura las credenciales de GCP en tu entorno")
        print("2. Crea el bucket de GCS si no existe")
        print("3. Prueba la aplicación con archivos reales")
        print("4. Monitorea los logs para verificar el funcionamiento")
    else:
        print("⚠️  Algunas pruebas fallaron. Revisa los errores antes de continuar.")
        print("\n🔧 Posibles soluciones:")
        print("1. Instala las dependencias: pip install -r requirements.txt")
        print("2. Configura las variables de entorno en .env")
        print("3. Verifica las credenciales de GCP")
        print("4. Asegúrate de que el bucket de GCS existe")

if __name__ == "__main__":
    main() 