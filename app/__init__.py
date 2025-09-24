import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_cors import CORS
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

# Importar configuraciones
from app.config import Config  # Configuración para desarrollo

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
login_manager.login_message_category = 'info'

def create_app(config_name=None):
    """Factory function para crear la aplicación Flask"""
    app = Flask(__name__)
    
    # Detectar ambiente
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    # Cargar configuración para desarrollo
    config_obj = Config()  # Instanciar para ejecutar __init__
    app.config.from_object(Config)
    
    # Configurar logging
    setup_logging(app, config_name)
    
    # Inicializar extensiones
    db.init_app(app)
    migrate.init_app(app, db)  # Habilitado para aplicar migraciones
    login_manager.init_app(app)
    
    # Configurar CORS
    CORS(app)
    
    # Registrar Blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    
    # Configurar manejo de errores
    setup_error_handlers(app)
    
    # Log de inicialización
    app.logger.info(f'DROPI Validación de Proveedores iniciado en modo {config_name}')
    
    return app

def setup_logging(app, config_name):
    """Configurar logging para desarrollo"""
    # Logging simple para desarrollo
    logging.basicConfig(level=logging.INFO)

def setup_error_handlers(app):
    """Configurar manejo de errores"""
    @app.errorhandler(404)
    def not_found_error(error):
        from flask import render_template
        return render_template('errors/404.html'), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('errors/500.html'), 500
    
    @app.errorhandler(413)
    def file_too_large(error):
        from flask import flash, redirect, url_for
        flash('El archivo es demasiado grande. Tamaño máximo: 16MB', 'error')
        return redirect(url_for('main.submit_form')) 