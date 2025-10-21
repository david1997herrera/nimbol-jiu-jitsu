"""
Rutas de autenticación para Nimbol Brazilian Jiu Jitsu
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import User, DatabaseManager, db
from app.utils import flash_success, flash_error, flash_warning

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Página de login"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        
        if not username or not password:
            flash_error('Usuario y contraseña son requeridos')
            return render_template('login.html')
        
        user = DatabaseManager.get_user_by_username(username)
        
        if user and user.check_password(password) and user.is_active:
            session['user_id'] = user.id
            session['username'] = user.username
            session['role'] = user.role
            session.permanent = True
            
            flash_success(f'¡Bienvenido, {user.full_name}!')
            return redirect(url_for('main.dashboard'))
        else:
            flash_error('Usuario o contraseña incorrectos')
    
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    """Cerrar sesión"""
    username = session.get('username', 'Usuario')
    session.clear()
    flash_success(f'Sesión cerrada correctamente. ¡Hasta luego, {username}!')
    return redirect(url_for('main.index'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Registro de nuevos usuarios (solo para administradores)"""
    # Esta funcionalidad se implementará si es necesaria
    flash_warning('El registro está deshabilitado. Contacta al administrador.')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
def profile():
    """Perfil del usuario actual"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    user = DatabaseManager.get_user_by_id(session['user_id'])
    if not user:
        session.clear()
        return redirect(url_for('auth.login'))
    
    return redirect(url_for('student.my_profile') if user.is_student() else url_for('admin.profile'))

@auth_bp.route('/change-password', methods=['POST'])
def change_password():
    """Cambiar contraseña"""
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    
    from flask import jsonify
    from app.utils import json_response
    
    try:
        data = request.get_json()
        current_password = data.get('current_password', '')
        new_password = data.get('new_password', '')
        
        if not current_password or not new_password:
            return jsonify(json_response(False, 'Todos los campos son requeridos'))
        
        if len(new_password) < 6:
            return jsonify(json_response(False, 'La nueva contraseña debe tener al menos 6 caracteres'))
        
        user = DatabaseManager.get_user_by_id(session['user_id'])
        if not user:
            return jsonify(json_response(False, 'Usuario no encontrado'))
        
        if not user.check_password(current_password):
            return jsonify(json_response(False, 'Contraseña actual incorrecta'))
        
        user.set_password(new_password)
        db.session.commit()
        
        return jsonify(json_response(True, 'Contraseña cambiada exitosamente'))
        
    except Exception as e:
        return jsonify(json_response(False, f'Error al cambiar contraseña: {str(e)}'))

@auth_bp.route('/forgot-password')
def forgot_password():
    """Recuperar contraseña"""
    # Esta funcionalidad se puede implementar más adelante
    flash_warning('Funcionalidad de recuperación de contraseña no disponible')
    return redirect(url_for('auth.login'))
