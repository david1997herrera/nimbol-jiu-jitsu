"""
Paquete principal de la aplicación Nimbol Brazilian Jiu Jitsu
"""
from flask import Flask
from config import config

def create_app(config_name='default'):
    """Factory function para crear la aplicación"""
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    
    # Cargar configuración
    app.config.from_object(config[config_name])
    config[config_name].init_app(app)
    
    # Inicializar extensiones
    from app.models import db
    db.init_app(app)
    
    # Registrar filtros personalizados
    from app.utils import DateHelper
    app.jinja_env.globals.update(moment=DateHelper.now)
    
    # Registrar blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.admin import admin_bp
    from app.routes.student import student_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    
    # Rutas de login y logout (compatibilidad con el código existente)
    @app.route('/login')
    def login_redirect():
        return redirect(url_for('auth.login'))
    
    @app.route('/logout')
    def logout_redirect():
        return redirect(url_for('auth.logout'))
    
    return app
