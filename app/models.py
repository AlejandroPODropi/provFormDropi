from datetime import datetime
from enum import Enum
from app import db, login_manager
from flask_login import UserMixin

class ProviderType(Enum):
    NATURAL = "Natural"
    JURIDICO = "Jurídico"

class SubmissionStatus(Enum):
    PENDIENTE = "pendiente"
    APROBADO = "aprobado"
    RECHAZADO = "rechazado"

class DropiUser(db.Model, UserMixin):
    """Empleados de Dropi encargados de validar proveedores"""
    __tablename__ = 'dropi_user'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)  # Debe ser @dropi.co
    password = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)

    submissions = db.relationship('Submission', backref='dropi_user', lazy=True)

    def __repr__(self):
        return f"<DropiUser {self.nombre}>"

@login_manager.user_loader
def load_user(user_id):
    return DropiUser.query.get(int(user_id))

class Submission(db.Model):
    """Validación de un proveedor realizada por un empleado de Dropi"""
    __tablename__ = 'submission'
    id = db.Column(db.Integer, primary_key=True)
    dropi_user_id = db.Column(db.Integer, db.ForeignKey('dropi_user.id'), nullable=False)
    
    # Datos del proveedor que se está validando
    proveedor_nombre = db.Column(db.String(150), nullable=False)
    proveedor_tipo = db.Column(db.Enum(ProviderType), nullable=False)
    proveedor_identificacion = db.Column(db.String(50), nullable=False)
    proveedor_email = db.Column(db.String(120), nullable=False)
    proveedor_pais = db.Column(db.String(50), nullable=False)
    
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum(SubmissionStatus), default=SubmissionStatus.PENDIENTE)
    drive_folder_id = db.Column(db.String(100), nullable=False)

    responses = db.relationship('FieldResponse', backref='submission', lazy=True)

    def __repr__(self):
        return f"<Submission {self.id} - {self.proveedor_nombre} by {self.dropi_user.nombre}>"

class FieldResponse(db.Model):
    __tablename__ = 'field_response'
    id = db.Column(db.Integer, primary_key=True)
    submission_id = db.Column(db.Integer, db.ForeignKey('submission.id'), nullable=False)
    field_key = db.Column(db.String(100), nullable=False)
    field_label = db.Column(db.String(200), nullable=False)
    value_text = db.Column(db.Text)
    file_drive_id = db.Column(db.String(100))
    file_name = db.Column(db.String(200))

    def __repr__(self):
        return f"<FieldResponse {self.field_key} for Submission {self.submission_id}>" 