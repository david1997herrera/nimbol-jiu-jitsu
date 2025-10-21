"""
Aplicación principal refactorizada para Nimbol Brazilian Jiu Jitsu
"""
import os
from app import create_app
from app.models import DatabaseManager

# Crear aplicación
app = create_app(os.environ.get('FLASK_CONFIG', 'default'))

@app.shell_context_processor
def make_shell_context():
    """Contexto para shell de Flask"""
    return {
        'db': DatabaseManager.db,
        'User': DatabaseManager.User,
        'Payment': DatabaseManager.Payment,
        'DatabaseManager': DatabaseManager
    }

@app.cli.command()
def init_db():
    """Comando CLI para inicializar la base de datos"""
    DatabaseManager.create_tables()
    DatabaseManager.create_admin_user()
    print("Base de datos inicializada correctamente")

@app.cli.command()
def create_admin():
    """Comando CLI para crear usuario administrador"""
    admin = DatabaseManager.create_admin_user()
    print(f"Usuario admin creado: {admin.username}")

if __name__ == '__main__':
    with app.app_context():
        # Crear tablas si no existen
        DatabaseManager.create_tables()
        
        # Crear usuario admin si no existe
        DatabaseManager.create_admin_user()
    
    # Ejecutar aplicación
    app.run(debug=True, host='0.0.0.0', port=3004)
