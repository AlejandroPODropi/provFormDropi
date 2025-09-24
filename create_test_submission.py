#!/usr/bin/env python3
"""
Script para crear una validación de prueba
"""

import os
import sys
from datetime import datetime
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

# Agregar el directorio del proyecto al path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import DropiUser, Submission, FieldResponse, SubmissionStatus, ProviderType

def create_test_submission():
    """Crear una validación de prueba"""
    
    app = create_app()
    
    with app.app_context():
        try:
            # Verificar si existe el usuario admin
            admin_user = DropiUser.query.filter_by(email='admin@dropi.co').first()
            
            if not admin_user:
                print("❌ Usuario administrador no encontrado")
                print("Ejecuta primero: python init_db.py")
                return False
            
            # Verificar si ya existe una validación de prueba
            existing_test = Submission.query.filter_by(
                proveedor_nombre="Empresa de Prueba",
                proveedor_identificacion="900123456-7"
            ).first()
            
            if existing_test:
                print("✅ Validación de prueba ya existe")
                print(f"ID: {existing_test.id}")
                return True
            
            # Crear validación de prueba
            test_submission = Submission(
                dropi_user_id=admin_user.id,
                proveedor_nombre="Empresa de Prueba",
                proveedor_tipo=ProviderType.JURIDICO,
                proveedor_identificacion="900123456-7",
                proveedor_email="test@empresa.com",
                proveedor_pais="Colombia",
                status=SubmissionStatus.PENDIENTE,
                drive_folder_id="test_folder_123",
                timestamp=datetime.utcnow()
            )
            
            db.session.add(test_submission)
            db.session.flush()  # Para obtener el ID
            
            # Crear algunas respuestas de ejemplo
            test_responses = [
                {
                    'field_key': 'nombre',
                    'field_label': 'Razón Social / Nombre Comercial',
                    'value_text': 'Empresa de Prueba S.A.S.'
                },
                {
                    'field_key': 'email',
                    'field_label': 'Correo Electrónico',
                    'value_text': 'test@empresa.com'
                },
                {
                    'field_key': 'telefono',
                    'field_label': 'Teléfono de Contacto',
                    'value_text': '3001234567'
                },
                {
                    'field_key': 'direccion',
                    'field_label': 'Dirección Comercial',
                    'value_text': 'Calle 123 # 45-67, Bogotá'
                },
                {
                    'field_key': 'departamento',
                    'field_label': 'Departamento',
                    'value_text': 'Cundinamarca'
                },
                {
                    'field_key': 'ciudad',
                    'field_label': 'Ciudad',
                    'value_text': 'Bogotá'
                }
            ]
            
            for resp_data in test_responses:
                response = FieldResponse(
                    submission_id=test_submission.id,
                    field_key=resp_data['field_key'],
                    field_label=resp_data['field_label'],
                    value_text=resp_data['value_text'],
                    file_drive_id=None,
                    file_name=None
                )
                db.session.add(response)
            
            db.session.commit()
            
            print("✅ Validación de prueba creada exitosamente")
            print(f"ID: {test_submission.id}")
            print(f"Proveedor: {test_submission.proveedor_nombre}")
            print(f"Email: {test_submission.proveedor_email}")
            print(f"Estado: {test_submission.status.value}")
            print(f"Respuestas creadas: {len(test_responses)}")
            
            return True
            
        except Exception as e:
            db.session.rollback()
            print(f"❌ Error al crear validación de prueba: {str(e)}")
            return False

if __name__ == "__main__":
    print("🚀 DROPI - Crear Validación de Prueba")
    print("=" * 40)
    
    success = create_test_submission()
    
    if success:
        print("\n✅ Validación de prueba creada correctamente")
        print("Ahora puedes probar la funcionalidad de eliminación")
    else:
        print("\n❌ Error al crear la validación de prueba") 