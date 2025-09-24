#!/usr/bin/env python3
"""
Script para inicializar la base de datos y crear las tablas necesarias
"""

import os
import sys
import logging
from logging.handlers import RotatingFileHandler
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_logging():
    """Configurar logging para el script"""
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    file_handler = RotatingFileHandler(
        'logs/db_init.log',
        maxBytes=10240,
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    file_handler.setLevel(logging.INFO)
    logger.addHandler(file_handler)

def create_tables(engine):
    """Crear las tablas necesarias en la base de datos"""
    try:
        # Crear enum para tipos de proveedor
        engine.execute(text("""
            DO $$ BEGIN
                CREATE TYPE provider_type AS ENUM ('NATURAL', 'JURIDICO');
            EXCEPTION
                WHEN duplicate_object THEN null;
            END $$;
        """))
        logger.info("Enum provider_type creado o ya existente")

        # Crear enum para estados de submission
        engine.execute(text("""
            DO $$ BEGIN
                CREATE TYPE submission_status AS ENUM ('PENDIENTE', 'APROBADO', 'RECHAZADO');
            EXCEPTION
                WHEN duplicate_object THEN null;
            END $$;
        """))
        logger.info("Enum submission_status creado o ya existente")

        # Crear tabla dropi_user
        engine.execute(text("""
            CREATE TABLE IF NOT EXISTS dropi_user (
                id SERIAL PRIMARY KEY,
                nombre VARCHAR(150) NOT NULL,
                email VARCHAR(120) UNIQUE NOT NULL,
                password VARCHAR(255) NOT NULL,
                is_admin BOOLEAN DEFAULT FALSE,
                is_active BOOLEAN DEFAULT TRUE,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        logger.info("Tabla dropi_user creada o ya existente")

        # Crear tabla submission
        engine.execute(text("""
            CREATE TABLE IF NOT EXISTS submission (
                id SERIAL PRIMARY KEY,
                dropi_user_id INTEGER REFERENCES dropi_user(id) NOT NULL,
                proveedor_nombre VARCHAR(150) NOT NULL,
                proveedor_tipo provider_type NOT NULL,
                proveedor_identificacion VARCHAR(50) NOT NULL,
                proveedor_email VARCHAR(120) NOT NULL,
                proveedor_pais VARCHAR(50) NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status submission_status DEFAULT 'PENDIENTE',
                drive_folder_id VARCHAR(100) NOT NULL
            );
        """))
        logger.info("Tabla submission creada o ya existente")

        # Crear tabla field_response (nueva estructura)
        engine.execute(text("""
            CREATE TABLE IF NOT EXISTS field_response (
                id SERIAL PRIMARY KEY,
                submission_id INTEGER REFERENCES submission(id) NOT NULL,
                field_key VARCHAR(100) NOT NULL,
                field_label VARCHAR(200) NOT NULL,
                value_text TEXT,
                file_drive_id VARCHAR(100),
                file_name VARCHAR(255),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """))
        logger.info("Tabla field_response creada o ya existente")

        # Crear índices para mejorar rendimiento
        engine.execute(text("""
            CREATE INDEX IF NOT EXISTS idx_field_response_submission_id 
            ON field_response(submission_id);
        """))
        logger.info("Índices creados o ya existentes")

    except SQLAlchemyError as e:
        logger.error(f"Error al crear las tablas: {str(e)}")
        raise

def create_admin_user(engine):
    """Crear usuario administrador si no existe"""
    try:
        # Verificar si ya existe el usuario admin
        result = engine.execute(text(
            "SELECT id FROM dropi_user WHERE email = 'admin@dropi.co'"
        )).fetchone()
        
        if not result:
            # Crear usuario administrador
            hashed_password = generate_password_hash('Admin123')
            engine.execute(text("""
                INSERT INTO dropi_user (nombre, email, password, is_admin, is_active)
                VALUES ('Administrador DROPI', 'admin@dropi.co', :password, TRUE, TRUE)
            """), {"password": hashed_password})
            logger.info("Usuario administrador creado exitosamente")
        else:
            logger.info("Usuario administrador ya existe")

    except SQLAlchemyError as e:
        logger.error(f"Error al crear usuario administrador: {str(e)}")
        raise

def verify_tables(engine):
    """Verificar que todas las tablas existen"""
    try:
        tables = ['dropi_user', 'submission', 'field_response']
        for table in tables:
            result = engine.execute(text(f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = '{table}'
                );
            """)).fetchone()
            
            if result[0]:
                logger.info(f"✅ Tabla {table} existe")
            else:
                logger.error(f"❌ Tabla {table} NO existe")
                return False
        
        return True

    except SQLAlchemyError as e:
        logger.error(f"Error al verificar tablas: {str(e)}")
        return False

def main():
    """Función principal"""
    try:
        # Configurar logging
        setup_logging()
        logger.info("Iniciando inicialización de base de datos...")

        # Cargar variables de entorno
        load_dotenv()
        
        # Obtener URL de la base de datos
        database_url = os.getenv('DATABASE_URL')
        if not database_url:
            logger.error("DATABASE_URL no está configurada en las variables de entorno")
            sys.exit(1)

        # Crear engine de SQLAlchemy
        engine = create_engine(database_url)
        
        # Crear tablas
        create_tables(engine)
        
        # Verificar que las tablas se crearon correctamente
        if not verify_tables(engine):
            logger.error("❌ Error: No todas las tablas se crearon correctamente")
            sys.exit(1)
        
        # Crear usuario administrador
        create_admin_user(engine)
        
        logger.info("✅ Inicialización de base de datos completada exitosamente")

    except Exception as e:
        logger.error(f"❌ Error durante la inicialización: {str(e)}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main() 