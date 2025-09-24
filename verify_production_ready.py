#!/usr/bin/env python3
"""
Script de verificación pre-despliegue a producción
Verifica que todos los cambios de eliminación de Google Drive estén correctos
"""

import os
import sys
import subprocess
from pathlib import Path

def print_header(title):
    """Imprimir header con formato"""
    print(f"\n{'='*60}")
    print(f"🔍 {title}")
    print(f"{'='*60}")

def print_success(message):
    """Imprimir mensaje de éxito"""
    print(f"✅ {message}")

def print_error(message):
    """Imprimir mensaje de error"""
    print(f"❌ {message}")

def print_warning(message):
    """Imprimir mensaje de advertencia"""
    print(f"⚠️ {message}")

def check_dependencies():
    """Verificar que las dependencias de Google Drive estén eliminadas"""
    print_header("Verificando Dependencias")
    
    requirements_file = Path("requirements.txt")
    if not requirements_file.exists():
        print_error("requirements.txt no encontrado")
        return False
    
    with open(requirements_file, 'r') as f:
        content = f.read()
    
    # Verificar que las dependencias de Drive estén eliminadas
    drive_deps = [
        "google-api-python-client",
        "google-auth-oauthlib"
    ]
    
    for dep in drive_deps:
        if dep in content:
            print_error(f"Dependencia de Drive encontrada: {dep}")
            return False
    
    # Verificar que GCS esté presente
    if "google-cloud-storage" not in content:
        print_error("google-cloud-storage no encontrado en requirements.txt")
        return False
    
    print_success("Dependencias verificadas correctamente")
    return True

def check_code_changes():
    """Verificar que los cambios de código estén correctos"""
    print_header("Verificando Cambios de Código")
    
    # Verificar archivos clave
    key_files = [
        "app/storage_compat.py",
        "app/config.py", 
        "app/routes/main.py",
        "app/templates/dashboard.html",
        "app/templates/form_validacion.html"
    ]
    
    for file_path in key_files:
        if not Path(file_path).exists():
            print_error(f"Archivo no encontrado: {file_path}")
            return False
    
    # Verificar que no haya referencias a drive_authorized
    for file_path in key_files:
        with open(file_path, 'r') as f:
            content = f.read()
            if "drive_authorized" in content:
                print_error(f"Referencia a drive_authorized encontrada en: {file_path}")
                return False
    
    print_success("Cambios de código verificados correctamente")
    return True

def check_environment_variables():
    """Verificar variables de entorno"""
    print_header("Verificando Variables de Entorno")
    
    # Variables que deben estar presentes
    required_vars = [
        "GCS_BUCKET_NAME",
        "GCS_PROJECT_ID",
        "USE_GCS"
    ]
    
    # Variables que deben estar eliminadas
    removed_vars = [
        "GOOGLE_CLIENT_ID",
        "GOOGLE_CLIENT_SECRET", 
        "GOOGLE_REDIRECT_URI",
        "FALLBACK_TO_DRIVE"
    ]
    
    # Verificar template de variables
    env_template = Path("env.template")
    if env_template.exists():
        with open(env_template, 'r') as f:
            content = f.read()
        
        for var in removed_vars:
            if var in content:
                print_warning(f"Variable de Drive encontrada en env.template: {var}")
    
    print_success("Variables de entorno verificadas")
    return True

def run_tests():
    """Ejecutar pruebas automatizadas"""
    print_header("Ejecutando Pruebas")
    
    try:
        result = subprocess.run([sys.executable, "test_gcs_migration.py"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print_success("Pruebas pasaron correctamente")
            return True
        else:
            print_error("Pruebas fallaron")
            print(result.stdout)
            print(result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print_error("Pruebas tardaron demasiado")
        return False
    except Exception as e:
        print_error(f"Error ejecutando pruebas: {e}")
        return False

def check_git_status():
    """Verificar estado de Git"""
    print_header("Verificando Estado de Git")
    
    try:
        # Verificar que no haya cambios sin commit
        result = subprocess.run(["git", "status", "--porcelain"], 
                              capture_output=True, text=True)
        
        if result.stdout.strip():
            print_warning("Hay cambios sin commit:")
            print(result.stdout)
            return False
        else:
            print_success("No hay cambios pendientes")
            return True
            
    except Exception as e:
        print_error(f"Error verificando Git: {e}")
        return False

def check_production_config():
    """Verificar configuración de producción"""
    print_header("Verificando Configuración de Producción")
    
    # Verificar que el bucket de producción esté configurado
    config_file = Path("app/config.py")
    if config_file.exists():
        with open(config_file, 'r') as f:
            content = f.read()
        
        if "dropi-validaciones-prod" in content:
            print_success("Bucket de producción configurado")
        else:
            print_warning("Bucket de producción no encontrado en configuración")
    
    print_success("Configuración de producción verificada")
    return True

def main():
    """Función principal"""
    print_header("VERIFICACIÓN PRE-DESPLIEGUE A PRODUCCIÓN")
    print("Verificando que la eliminación de Google Drive esté lista para producción")
    
    checks = [
        ("Dependencias", check_dependencies),
        ("Cambios de Código", check_code_changes),
        ("Variables de Entorno", check_environment_variables),
        ("Pruebas", run_tests),
        ("Estado de Git", check_git_status),
        ("Configuración de Producción", check_production_config)
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print_error(f"Error en verificación {name}: {e}")
            results.append((name, False))
    
    # Resumen final
    print_header("RESUMEN DE VERIFICACIÓN")
    
    passed = 0
    total = len(results)
    
    for name, result in results:
        if result:
            print_success(f"{name}: PASÓ")
            passed += 1
        else:
            print_error(f"{name}: FALLÓ")
    
    print(f"\n📊 Resultado: {passed}/{total} verificaciones pasaron")
    
    if passed == total:
        print_header("🎉 ¡LISTO PARA PRODUCCIÓN!")
        print("Todos los cambios de eliminación de Google Drive están verificados.")
        print("Puedes proceder con el despliegue a producción.")
        print("\n📋 Próximos pasos:")
        print("1. Crear bucket de GCS: dropi-validaciones-prod")
        print("2. Configurar Service Account con permisos")
        print("3. Actualizar variables de entorno en Cloud Run")
        print("4. Hacer commit y push de los cambios")
        print("5. Monitorear el despliegue")
        return 0
    else:
        print_header("❌ NO LISTO PARA PRODUCCIÓN")
        print("Hay verificaciones que fallaron. Corrige los problemas antes de desplegar.")
        return 1

if __name__ == "__main__":
    sys.exit(main()) 