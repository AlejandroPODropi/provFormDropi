from flask import Blueprint, render_template, redirect, url_for, flash, request, current_app
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import DropiUser

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        current_app.logger.info(f"Intento de registro para email: {email}")
        
        # Validar que todos los campos estén presentes
        if not all([nombre, email, password, confirm_password]):
            flash('Todos los campos son obligatorios.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Validar que las contraseñas coincidan
        if password != confirm_password:
            flash('Las contraseñas no coinciden. Por favor, verifica que ambas contraseñas sean iguales.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Validar longitud mínima de contraseña
        if len(password) < 6:
            flash('La contraseña debe tener al menos 6 caracteres.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Validar que el email sea de dominio dropi.co
        if not email.endswith('@dropi.co'):
            flash('Solo empleados de Dropi (dominio @dropi.co) pueden registrarse.', 'danger')
            return redirect(url_for('auth.register'))
        
        # Validar que el email no esté ya registrado
        user_exists = DropiUser.query.filter_by(email=email).first()
        if user_exists:
            flash('Este correo ya está registrado.', 'danger')
            return redirect(url_for('auth.register'))
        
        hashed_pw = generate_password_hash(password)
        new_user = DropiUser(
            nombre=nombre,
            email=email,
            password=hashed_pw
        )
        try:
            db.session.add(new_user)
            db.session.commit()
            current_app.logger.info(f"Usuario registrado exitosamente: {email}")
            flash('Registro exitoso. Bienvenido al equipo de validación de Dropi.', 'success')
            return redirect(url_for('auth.login'))
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error al registrar usuario: {str(e)}")
            flash('Error al registrar usuario. Por favor, intenta nuevamente.', 'danger')
            return redirect(url_for('auth.register'))
    
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Mantener solo logs de advertencia y error
        user = DropiUser.query.filter_by(email=email).first()
        
        if user:
            if check_password_hash(user.password, password):
                login_user(user)
                current_app.logger.info(f"Usuario autenticado: {email}")
                return redirect(url_for('main.dashboard'))
            else:
                current_app.logger.warning(f"Contraseña incorrecta para: {email}")
        else:
            current_app.logger.warning(f"Usuario no encontrado: {email}")
        
        flash('Credenciales inválidas.', 'danger')
    
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    current_app.logger.info(f"Usuario cerrando sesión: {current_user.email}")
    logout_user()
    return redirect(url_for('auth.login'))

@auth_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return redirect(url_for('auth.login')) 