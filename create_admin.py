#!/usr/bin/env python3
"""
Script para crear usuarios administradores en DROPI FastAPI
Uso: python create_admin.py <nombre> <email> <password>
"""

import sys
import asyncio
from typing import Optional
from sqlmodel import Session, select

# Importar componentes FastAPI
from app.core.database import get_engine
from app.models.submission import DropiUser, UserRole
from app.services.auth import get_auth_service

async def create_admin_user(nombre: str, email: str, password: str) -> bool:
    """Crear un usuario administrador"""
    try:
        engine = get_engine()
        auth_service = get_auth_service()
        
        with Session(engine) as session:
            # Verificar si el usuario ya existe
            existing_user = session.exec(
                select(DropiUser).where(DropiUser.email == email)
            ).first()
            
            if existing_user:
                print(f"❌ El usuario {email} ya existe.")
                response = input("¿Convertir en administrador? (s/n): ")
                if response.lower() == 's':
                    existing_user.is_admin = True
                    existing_user.role = UserRole.ADMIN
                    session.add(existing_user)
                    session.commit()
                    print(f"✅ Usuario {email} convertido a administrador.")
                    return True
                return False
            
            # Crear hash de contraseña
            password_hash = auth_service.get_password_hash(password)
            
            # Crear nuevo usuario administrador
            new_user = DropiUser(
                nombre=nombre,
                email=email,
                password_hash=password_hash,
                is_admin=True,
                role=UserRole.ADMIN,
                is_active=True
            )
            
            session.add(new_user)
            session.commit()
            session.refresh(new_user)
            
            print(f"✅ Usuario administrador creado exitosamente:")
            print(f"   ID: {new_user.id}")
            print(f"   Nombre: {nombre}")
            print(f"   Email: {email}")
            print(f"   Rol: {new_user.role.value}")
            print(f"   Admin: {new_user.is_admin}")
            
            return True
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def validate_inputs(nombre: str, email: str, password: str) -> bool:
    """Validar inputs del usuario"""
    if not nombre or len(nombre.strip()) < 2:
        print("❌ Error: El nombre debe tener al menos 2 caracteres")
        return False
    
    if not email.endswith('@dropi.co'):
        print("❌ Error: El email debe ser del dominio @dropi.co")
        return False
    
    if len(password) < 8:
        print("❌ Error: La contraseña debe tener al menos 8 caracteres")
        return False
    
    return True

async def main():
    """Función principal"""
    if len(sys.argv) != 4:
        print("Uso: python create_admin.py <nombre> <email> <password>")
        print("Ejemplo: python create_admin.py 'Juan Pérez' 'juan.perez@dropi.co' 'admin123'")
        sys.exit(1)
    
    nombre = sys.argv[1].strip()
    email = sys.argv[2].strip().lower()
    password = sys.argv[3]
    
    # Validar inputs
    if not validate_inputs(nombre, email, password):
        sys.exit(1)
    
    print(f"🔧 Creando usuario administrador...")
    print(f"   Nombre: {nombre}")
    print(f"   Email: {email}")
    
    # Crear usuario
    success = await create_admin_user(nombre, email, password)
    
    if success:
        print("✅ Proceso completado exitosamente")
    else:
        print("❌ Error durante la creación del usuario")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())