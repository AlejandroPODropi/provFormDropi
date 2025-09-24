#!/usr/bin/env python3
"""
Script para crear usuarios administradores en DROPI Validación de Proveedores
Uso: python create_admin_user.py <nombre> <email> <password>
"""

import sys
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Agregar el directorio de la aplicación al path
sys.path.insert(0, '/opt/dropi-app')

from app import create_app, db
from app.models import DropiUser
from werkzeug.security import generate_password_hash

def create_admin_user(nombre, email, password):
    """Crear un usuario administrador"""
    app = create_app()
    
    with app.app_context():
        # Verificar si el usuario ya existe
        existing_user = DropiUser.query.filter_by(email=email).first()
        if existing_user:
            print(f"❌ El usuario {email} ya existe.")
            # Preguntamos si queremos convertirlo en admin
            response = input("¿Convertir en administrador? (s/n): ")
            if response.lower() == 's':
                existing_user.is_admin = True
                db.session.commit()
                print(f"✅ Usuario {email} convertido a administrador.")
            return
        
        # Crear nuevo usuario
        hashed_password = generate_password_hash(password)
        new_user = DropiUser(
            nombre=nombre,
            email=email,
            hashed_password=hashed_password,
            is_admin=True
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        print(f"✅ Usuario administrador creado exitosamente:")
        print(f"   Nombre: {nombre}")
        print(f"   Email: {email}")
        print(f"   Admin: Sí")

def main():
    if len(sys.argv) != 4:
        print("Uso: python create_admin_user.py <nombre> <email> <password>")
        print("Ejemplo: python create_admin_user.py 'Juan Pérez' 'juan.perez@dropi.co' 'admin123'")
        sys.exit(1)
    
    nombre = sys.argv[1]
    email = sys.argv[2]
    password = sys.argv[3]
    
    # Validar que el email sea de dropi.co
    if not email.endswith('@dropi.co'):
        print("❌ Error: El email debe ser del dominio @dropi.co")
        sys.exit(1)
    
    try:
        create_admin_user(nombre, email, password)
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main() 