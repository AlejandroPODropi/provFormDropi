import os
import logging
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash
from dotenv import load_dotenv
from datetime import datetime
import enum

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Cargar variables de entorno
load_dotenv()

# Crear la aplicación Flask
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://dropi_user:dropi2025@localhost:5432/postgres')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Inicializar la base de datos
db = SQLAlchemy(app)

# Enums
class ProviderType(enum.Enum):
    NATURAL = 'NATURAL'
    JURIDICO = 'JURIDICO'

class SubmissionStatus(enum.Enum):
    PENDIENTE = 'PENDIENTE'
    APROBADO = 'APROBADO'
    RECHAZADO = 'RECHAZADO'

# Definir los modelos
class DropiUser(db.Model):
    __tablename__ = 'dropi_user'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    submissions = db.relationship('Submission', backref='dropi_user', lazy=True)

class Submission(db.Model):
    __tablename__ = 'submission'
    id = db.Column(db.Integer, primary_key=True)
    dropi_user_id = db.Column(db.Integer, db.ForeignKey('dropi_user.id'), nullable=False)
    proveedor_nombre = db.Column(db.String(150), nullable=False)
    proveedor_tipo = db.Column(db.Enum(ProviderType), nullable=False)
    proveedor_identificacion = db.Column(db.String(50), nullable=False)
    proveedor_email = db.Column(db.String(120), nullable=False)
    proveedor_pais = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum(SubmissionStatus), default=SubmissionStatus.PENDIENTE)
    drive_folder_id = db.Column(db.String(100), nullable=False)
    responses = db.relationship('FieldResponse', backref='submission', lazy=True)

class FieldResponse(db.Model):
    __tablename__ = 'field_response'
    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submission.id'), nullable=False)
    field_name = db.Column(db.String(100), nullable=False)
    field_value = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

def create_tables():
    try:
        logger.info("Iniciando creación de tablas en la base de datos postgres...")
        with app.app_context():
            # Crear todas las tablas
            db.create_all()
            logger.info("Tablas creadas exitosamente")
    except Exception as e:
        logger.error(f"Error al crear las tablas: {str(e)}")
        raise

def create_admin_user():
    try:
        logger.info("Verificando usuario administrador...")
        with app.app_context():
            # Verificar si existe un usuario administrador
            admin = DropiUser.query.filter_by(email='admin@dropi.com').first()
            if not admin:
                logger.info("Creando usuario administrador...")
                admin = DropiUser(
                    nombre='Administrador',
                    email='admin@dropi.com',
                    password=generate_password_hash('Admin2025!'),
                    is_admin=True,
                    is_active=True
                )
                db.session.add(admin)
                db.session.commit()
                logger.info("Usuario administrador creado exitosamente")
            else:
                logger.info("El usuario administrador ya existe")
    except Exception as e:
        logger.error(f"Error al crear el usuario administrador: {str(e)}")
        raise

# if __name__ == '__main__':
#     create_tables()
#     create_admin_user() 