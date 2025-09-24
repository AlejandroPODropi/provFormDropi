#!/usr/bin/env python3
"""
Script principal para iniciar la aplicación DROPI Validación de Proveedores
"""

import os
import sys
import logging
import socket
from logging.handlers import RotatingFileHandler
from app import create_app
from dotenv import load_dotenv
from flask import abort, flash, redirect, url_for
from flask_login import login_required, current_user
from app.models import Submission, SubmissionStatus
from app import db

# Configurar logging básico
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def setup_logging(app):
    """Configurar logging para la aplicación"""
    if not os.path.exists('logs'):
        os.mkdir('logs')
    
    # Configurar archivo de log
    file_handler = RotatingFileHandler(
        'logs/dropi.log',
        maxBytes=10240,
        backupCount=10
    )
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    
    app.logger.setLevel(logging.INFO)
    app.logger.info('DROPI Validación de Proveedores iniciando...')

def find_available_port(start_port, max_attempts=10):
    """Encontrar un puerto disponible"""
    for port in range(start_port, start_port + max_attempts):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('', port))
                return port
        except OSError:
            continue
    return None

def main():
    """Función principal"""
    try:
        # Cargar variables de entorno
        load_dotenv()
        
        # Detectar ambiente
        flask_env = os.environ.get('FLASK_ENV', 'development')
        logger.info(f"Iniciando en modo: {flask_env}")
        
        # Crear aplicación
        app = create_app(config_name=flask_env)
        
        # Configurar logging
        setup_logging(app)
        
        if __name__ == '__main__':
            if flask_env == 'production':
                # En producción, usar Gunicorn
                app.logger.warning("En producción, use Gunicorn en lugar de este servidor de desarrollo.")
                app.logger.info("Comando: gunicorn --config gunicorn.conf.py run:app")
            
            # Para desarrollo local
            start_port = int(os.environ.get('PORT', 5001))
            
            # Solo buscar puerto disponible si no estamos en el proceso de recarga
            if not os.environ.get('WERKZEUG_RUN_MAIN'):
                port = find_available_port(start_port)
                
                if port is None:
                    logger.error(f"No se pudo encontrar un puerto disponible después de {start_port}")
                    sys.exit(1)
                
                if port != start_port:
                    logger.warning(f"Puerto {start_port} en uso, usando puerto {port} en su lugar")
                    if start_port == 5000:
                        logger.info("En macOS, puedes deshabilitar el servicio 'AirPlay Receiver' desde Preferencias del Sistema -> Compartir")
                
                # Guardar el puerto seleccionado para el proceso de recarga
                os.environ['FLASK_RUN_PORT'] = str(port)
            else:
                # En el proceso de recarga, usar el puerto ya seleccionado
                port = int(os.environ.get('FLASK_RUN_PORT', start_port))
            
            debug_mode = flask_env != 'production'
            
            app.run(
                debug=debug_mode,
                host='0.0.0.0',
                port=port,
                threaded=True,
                use_reloader=True
            )
    
    except Exception as e:
        logger.error(f"Error durante el inicio de la aplicación: {str(e)}", exc_info=True)
        sys.exit(1)

# Crear la aplicación para Gunicorn
load_dotenv()
flask_env = os.environ.get('FLASK_ENV', 'production')
app = create_app(config_name=flask_env)

if __name__ == '__main__':
    main() 