"""
Utilidades para la aplicación Nimbol Brazilian Jiu Jitsu
"""
import os
from functools import wraps
from flask import redirect, url_for, flash, session, request, current_app
from werkzeug.utils import secure_filename
from datetime import datetime, timedelta

def allowed_file(filename, allowed_extensions=None):
    """Verificar si el archivo tiene una extensión permitida"""
    if allowed_extensions is None:
        allowed_extensions = current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'pdf'})
    
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

def secure_filename_with_timestamp(filename):
    """Crear nombre de archivo seguro con timestamp"""
    if filename:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_')
        secure_name = secure_filename(filename)
        return timestamp + secure_name
    return None

def save_uploaded_file(file, upload_folder=None):
    """Guardar archivo subido"""
    if upload_folder is None:
        upload_folder = current_app.config['UPLOAD_FOLDER']
    
    if file and allowed_file(file.filename):
        filename = secure_filename_with_timestamp(file.filename)
        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)
        return filename
    return None

def login_required(f):
    """Decorador para requerir login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debes iniciar sesión para acceder a esta página', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorador para requerir permisos de administrador"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debes iniciar sesión para acceder a esta página', 'warning')
            return redirect(url_for('auth.login'))
        
        from app.models import DatabaseManager
        user = DatabaseManager.get_user_by_id(session['user_id'])
        
        if not user or not user.is_admin():
            flash('Acceso denegado. Se requiere permisos de administrador.', 'error')
            return redirect(url_for('main.dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

def student_required(f):
    """Decorador para requerir permisos de estudiante"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Debes iniciar sesión para acceder a esta página', 'warning')
            return redirect(url_for('auth.login'))
        
        from app.models import DatabaseManager
        user = DatabaseManager.get_user_by_id(session['user_id'])
        
        if not user or not user.is_student():
            flash('Acceso denegado. Se requiere permisos de estudiante.', 'error')
            return redirect(url_for('main.dashboard'))
        
        return f(*args, **kwargs)
    return decorated_function

def format_currency(amount):
    """Formatear cantidad como moneda"""
    return f"${amount:.2f}"

def format_date(date, format_str='%d/%m/%Y'):
    """Formatear fecha"""
    if isinstance(date, str):
        date = datetime.fromisoformat(date)
    return date.strftime(format_str)

def get_current_date():
    """Obtener fecha actual"""
    return datetime.now()

def get_current_date_string(format_str='%Y-%m-%d'):
    """Obtener fecha actual como string"""
    return datetime.now().strftime(format_str)

def calculate_period_end(start_date, months=1):
    """Calcular fecha de fin de período"""
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    end_date = start_date
    for _ in range(months):
        # Calcular el siguiente mes
        if end_date.month == 12:
            end_date = end_date.replace(year=end_date.year + 1, month=1)
        else:
            end_date = end_date.replace(month=end_date.month + 1)
    
    return end_date

def validate_payment_period(start_date, end_date):
    """Validar que el período de pago sea válido"""
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    return end_date > start_date

def get_status_badge_class(status):
    """Obtener clase CSS para badge de estado"""
    status_classes = {
        'approved': 'success',
        'pending': 'warning',
        'rejected': 'danger'
    }
    return status_classes.get(status, 'secondary')

def get_payment_method_badge_class(method):
    """Obtener clase CSS para badge de método de pago"""
    method_classes = {
        'cash': 'success',
        'transfer': 'info'
    }
    return method_classes.get(method, 'secondary')

def get_status_text(status):
    """Obtener texto legible del estado"""
    status_texts = {
        'approved': 'Aprobado',
        'pending': 'Pendiente',
        'rejected': 'Rechazado'
    }
    return status_texts.get(status, status.title())

def get_payment_method_text(method):
    """Obtener texto legible del método de pago"""
    method_texts = {
        'cash': 'Efectivo',
        'transfer': 'Transferencia'
    }
    return method_texts.get(method, method.title())

def flash_success(message):
    """Mostrar mensaje de éxito"""
    flash(message, 'success')

def flash_error(message):
    """Mostrar mensaje de error"""
    flash(message, 'error')

def flash_warning(message):
    """Mostrar mensaje de advertencia"""
    flash(message, 'warning')

def flash_info(message):
    """Mostrar mensaje informativo"""
    flash(message, 'info')

def is_ajax_request():
    """Verificar si es una petición AJAX"""
    return request.headers.get('X-Requested-With') == 'XMLHttpRequest'

def json_response(success=True, message='', data=None):
    """Crear respuesta JSON estandarizada"""
    response = {
        'success': success,
        'message': message
    }
    if data is not None:
        response['data'] = data
    return response

class DateHelper:
    """Helper para manejo de fechas"""
    
    @staticmethod
    def today():
        """Obtener fecha de hoy"""
        return datetime.now().date()
    
    @staticmethod
    def now():
        """Obtener fecha y hora actual"""
        return datetime.now()
    
    @staticmethod
    def days_from_now(days):
        """Obtener fecha X días desde ahora"""
        return datetime.now().date() + timedelta(days=days)
    
    @staticmethod
    def format_for_input(date):
        """Formatear fecha para input HTML"""
        if isinstance(date, str):
            date = datetime.fromisoformat(date).date()
        return date.strftime('%Y-%m-%d')
    
    @staticmethod
    def parse_input_date(date_string):
        """Parsear fecha de input HTML"""
        return datetime.strptime(date_string, '%Y-%m-%d').date()

class ValidationHelper:
    """Helper para validaciones"""
    
    @staticmethod
    def validate_email(email):
        """Validar formato de email"""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_phone(phone):
        """Validar formato de teléfono"""
        import re
        # Formato básico: números, espacios, guiones, paréntesis
        pattern = r'^[\d\s\-\(\)\+]+$'
        return re.match(pattern, phone) is not None
    
    @staticmethod
    def validate_username(username):
        """Validar formato de nombre de usuario"""
        import re
        # Solo letras, números y guiones bajos, 3-20 caracteres
        pattern = r'^[a-zA-Z0-9_]{3,20}$'
        return re.match(pattern, username) is not None
    
    @staticmethod
    def validate_amount(amount):
        """Validar monto"""
        try:
            amount_float = float(amount)
            return amount_float > 0
        except (ValueError, TypeError):
            return False

def delete_file_safely(filename):
    """Eliminar archivo de forma segura"""
    try:
        if filename:
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
    except Exception as e:
        print(f"Error al eliminar archivo {filename}: {e}")
    return False
