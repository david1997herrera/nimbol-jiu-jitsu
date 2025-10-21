"""
Rutas principales para Nimbol Brazilian Jiu Jitsu
"""
from flask import Blueprint, render_template, redirect, url_for, session
from app.models import DatabaseManager
from app.utils import login_required

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Página de inicio"""
    if 'user_id' in session:
        return redirect(url_for('main.dashboard'))
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard principal (redirige según el rol del usuario)"""
    user = DatabaseManager.get_user_by_id(session['user_id'])
    
    if user.is_admin():
        return redirect(url_for('admin.dashboard'))
    else:
        return redirect(url_for('student.dashboard'))

@main_bp.route('/about')
def about():
    """Página sobre la academia"""
    return render_template('about.html')

@main_bp.route('/contact')
def contact():
    """Página de contacto"""
    return render_template('contact.html')

@main_bp.route('/help')
def help():
    """Página de ayuda"""
    return render_template('help.html')
