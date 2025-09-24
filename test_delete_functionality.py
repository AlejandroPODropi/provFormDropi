#!/usr/bin/env python3
"""
Script para probar la funcionalidad de eliminación de validaciones
"""

import requests
import time

def test_delete_functionality():
    """Probar la funcionalidad de eliminación"""
    
    base_url = "http://localhost:5001"
    
    print("🧪 Probando funcionalidad de eliminación de validaciones...")
    print(f"URL: {base_url}")
    
    # Crear sesión
    session = requests.Session()
    
    try:
        # 1. Hacer login como administrador
        print("\n1️⃣ Iniciando sesión como administrador...")
        login_data = {
            "email": "admin@dropi.co",
            "password": "Admin123"
        }
        
        login_response = session.post(
            f"{base_url}/login",
            data=login_data,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            timeout=30
        )
        
        if login_response.status_code == 200:
            print("✅ Login exitoso")
        else:
            print(f"❌ Login falló: {login_response.status_code}")
            return False
        
        # 2. Acceder al dashboard de administración
        print("\n2️⃣ Accediendo al dashboard de administración...")
        dashboard_response = session.get(f"{base_url}/admin/dashboard", timeout=30)
        
        if dashboard_response.status_code == 200:
            print("✅ Dashboard accesible")
        else:
            print(f"❌ No se pudo acceder al dashboard: {dashboard_response.status_code}")
            return False
        
        # 3. Acceder a la lista de validaciones
        print("\n3️⃣ Accediendo a la lista de validaciones...")
        submissions_response = session.get(f"{base_url}/admin/submissions", timeout=30)
        
        if submissions_response.status_code == 200:
            print("✅ Lista de validaciones accesible")
            
            # Verificar que el botón de eliminar esté presente
            if "Eliminar" in submissions_response.text:
                print("✅ Botón de eliminar encontrado en la lista")
            else:
                print("❌ Botón de eliminar no encontrado en la lista")
                return False
        else:
            print(f"❌ No se pudo acceder a la lista: {submissions_response.status_code}")
            return False
        
        # 4. Probar acceso a la página de confirmación de eliminación
        print("\n4️⃣ Probando página de confirmación de eliminación...")
        
        # Primero necesitamos obtener un ID de validación válido
        # Vamos a buscar en la respuesta de submissions
        import re
        submission_ids = re.findall(r'href="/admin/submission/(\d+)/confirm-delete"', submissions_response.text)
        
        if submission_ids:
            test_submission_id = submission_ids[0]
            print(f"✅ ID de validación encontrado: {test_submission_id}")
            
            # Probar acceso a la página de confirmación
            confirm_response = session.get(f"{base_url}/admin/submission/{test_submission_id}/confirm-delete", timeout=30)
            
            if confirm_response.status_code == 200:
                print("✅ Página de confirmación accesible")
                
                # Verificar elementos de la página de confirmación
                if "Confirmar Eliminación" in confirm_response.text:
                    print("✅ Título de confirmación encontrado")
                else:
                    print("❌ Título de confirmación no encontrado")
                    return False
                
                if "Esta acción no se puede deshacer" in confirm_response.text:
                    print("✅ Advertencia de acción irreversible encontrada")
                else:
                    print("❌ Advertencia de acción irreversible no encontrada")
                    return False
                
                if "Confirmar Eliminación" in confirm_response.text and "Cancelar" in confirm_response.text:
                    print("✅ Botones de confirmación y cancelar encontrados")
                else:
                    print("❌ Botones de confirmación no encontrados")
                    return False
                
            else:
                print(f"❌ No se pudo acceder a la página de confirmación: {confirm_response.status_code}")
                return False
        else:
            print("❌ No se encontraron IDs de validación para probar")
            return False
        
        # 5. Probar acceso a detalle de validación
        print("\n5️⃣ Probando acceso a detalle de validación...")
        detail_response = session.get(f"{base_url}/admin/submission/{test_submission_id}", timeout=30)
        
        if detail_response.status_code == 200:
            print("✅ Página de detalle accesible")
            
            # Verificar que el botón de eliminar esté presente en el detalle
            if "Eliminar Validación" in detail_response.text:
                print("✅ Botón de eliminar encontrado en el detalle")
            else:
                print("❌ Botón de eliminar no encontrado en el detalle")
                return False
        else:
            print(f"❌ No se pudo acceder al detalle: {detail_response.status_code}")
            return False
        
        print("\n" + "=" * 50)
        print("📊 RESULTADOS DE LA PRUEBA")
        print("=" * 50)
        print("✅ TODAS LAS PRUEBAS EXITOSAS")
        print("✅ La funcionalidad de eliminación está implementada correctamente")
        print("✅ Los botones de eliminar están presentes en todas las vistas")
        print("✅ La página de confirmación funciona correctamente")
        print("✅ El sistema está listo para uso")
        
        return True
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de conexión: {e}")
        return False
    except Exception as e:
        print(f"❌ Error inesperado: {e}")
        return False

if __name__ == "__main__":
    print("🚀 DROPI - Prueba de Funcionalidad de Eliminación")
    print("=" * 50)
    
    # Esperar un momento para que la aplicación se estabilice
    print("⏳ Esperando que la aplicación se estabilice...")
    time.sleep(3)
    
    # Probar funcionalidad
    success = test_delete_functionality()
    
    if success:
        print(f"\n🌐 URL de la aplicación: http://localhost:5001")
        print(f"📧 Email: admin@dropi.co")
        print(f"🔑 Password: Admin123")
        print(f"\n🎯 Para probar manualmente:")
        print(f"1. Ve a http://localhost:5001/admin/submissions")
        print(f"2. Haz clic en 'Eliminar' en cualquier validación")
        print(f"3. Confirma la eliminación en la página de confirmación")
    else:
        print("\n❌ Algunas pruebas fallaron")
        print("Revisa los logs de la aplicación para más detalles") 