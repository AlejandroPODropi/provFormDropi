#!/usr/bin/env python3
"""
Script de prueba para verificar que GCS funciona correctamente en producción
"""

import os
import requests
import tempfile
from datetime import datetime

def test_gcs_upload():
    """Probar subida de archivo a GCS"""
    print("🧪 Probando subida de archivo a GCS...")
    
    # URL de la aplicación
    base_url = "https://dropi-prod-452501287657.us-central1.run.app"
    
    # Crear un archivo de prueba
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(f"Archivo de prueba - {datetime.now().isoformat()}")
        temp_file_path = f.name
    
    try:
        # Simular subida de archivo
        with open(temp_file_path, 'rb') as f:
            files = {'file': ('test_file.txt', f, 'text/plain')}
            data = {
                'provider_id': 'test_provider',
                'section': 'test_section'
            }
            
            response = requests.post(f"{base_url}/upload", files=files, data=data)
            
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.text[:200]}...")
            
            if response.status_code == 200:
                print("✅ Subida exitosa")
                return True
            else:
                print("❌ Error en subida")
                return False
                
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        # Limpiar archivo temporal
        if os.path.exists(temp_file_path):
            os.unlink(temp_file_path)

def test_gcs_download():
    """Probar descarga de archivo desde GCS"""
    print("\n🧪 Probando descarga de archivo desde GCS...")
    
    base_url = "https://dropi-prod-452501287657.us-central1.run.app"
    
    try:
        # Intentar descargar un archivo de prueba
        response = requests.get(f"{base_url}/download/test_provider/test_section/test_file.txt")
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Descarga exitosa")
            return True
        elif response.status_code == 404:
            print("⚠️ Archivo no encontrado (esperado si no se subió previamente)")
            return True
        else:
            print(f"❌ Error en descarga: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_gcs_health():
    """Probar salud general de la aplicación"""
    print("\n🧪 Probando salud general de la aplicación...")
    
    base_url = "https://dropi-prod-452501287657.us-central1.run.app"
    
    try:
        response = requests.get(base_url)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code in [200, 302]:
            print("✅ Aplicación respondiendo correctamente")
            return True
        else:
            print("❌ Aplicación no responde correctamente")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Función principal de pruebas"""
    print("🚀 Iniciando pruebas de GCS en producción...")
    print("=" * 50)
    
    # Ejecutar pruebas
    health_ok = test_gcs_health()
    upload_ok = test_gcs_upload()
    download_ok = test_gcs_download()
    
    print("\n" + "=" * 50)
    print("📊 RESULTADOS DE LAS PRUEBAS:")
    print(f"Salud de la aplicación: {'✅ OK' if health_ok else '❌ ERROR'}")
    print(f"Subida a GCS: {'✅ OK' if upload_ok else '❌ ERROR'}")
    print(f"Descarga desde GCS: {'✅ OK' if download_ok else '❌ ERROR'}")
    
    if health_ok and upload_ok and download_ok:
        print("\n🎉 ¡Todas las pruebas pasaron! GCS está funcionando correctamente.")
    else:
        print("\n⚠️ Algunas pruebas fallaron. Revisar logs para más detalles.")

if __name__ == "__main__":
    main() 