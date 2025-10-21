"""
Rutas del administrador para Nimbol Brazilian Jiu Jitsu
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session, jsonify
from app.models import User, Payment, DatabaseManager, db
from app.utils import (
    admin_required, flash_success, flash_error, flash_warning,
    json_response, format_currency, get_current_date_string,
    calculate_period_end, ValidationHelper
)

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    """Dashboard del administrador"""
    user = DatabaseManager.get_user_by_id(session['user_id'])
    stats = DatabaseManager.get_payment_statistics()
    recent_payments = DatabaseManager.get_recent_payments(5)
    expiring_students = DatabaseManager.get_expiring_students(5)
    
    return render_template('admin_dashboard.html',
                         user=user,
                         stats=stats,
                         recent_payments=recent_payments,
                         expiring_students=expiring_students)

@admin_bp.route('/users')
@admin_required
def manage_users():
    """Gestión de usuarios"""
    users = db.session.query(User).filter_by(role='student').order_by(User.created_at.desc()).all()
    return render_template('manage_users.html', users=users)

@admin_bp.route('/users/create', methods=['GET', 'POST'])
@admin_required
def create_user():
    """Crear nuevo usuario"""
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        full_name = request.form.get('full_name', '').strip()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()
        
        # Validaciones
        if not all([username, email, full_name, password]):
            flash_error('Todos los campos marcados con * son requeridos')
            return render_template('create_user.html')
        
        if not ValidationHelper.validate_username(username):
            flash_error('El nombre de usuario debe tener entre 3-20 caracteres y solo contener letras, números y guiones bajos')
            return render_template('create_user.html')
        
        if not ValidationHelper.validate_email(email):
            flash_error('El formato del email no es válido')
            return render_template('create_user.html')
        
        if len(password) < 6:
            flash_error('La contraseña debe tener al menos 6 caracteres')
            return render_template('create_user.html')
        
        if phone and not ValidationHelper.validate_phone(phone):
            flash_error('El formato del teléfono no es válido')
            return render_template('create_user.html')
        
        # Verificar si el usuario ya existe
        if db.session.query(User).filter_by(username=username).first():
            flash_error('El nombre de usuario ya existe')
            return render_template('create_user.html')
        
        if db.session.query(User).filter_by(email=email).first():
            flash_error('El email ya está registrado')
            return render_template('create_user.html')
        
        # Crear nuevo usuario
        new_user = User(
            username=username,
            email=email,
            full_name=full_name,
            phone=phone,
            role='student'
        )
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash_success(f'Usuario {full_name} creado exitosamente')
        return redirect(url_for('admin.manage_users'))
    
    return render_template('create_user.html')

@admin_bp.route('/payments')
@admin_required
def manage_payments():
    """Gestión de pagos"""
    payments = db.session.query(Payment).order_by(Payment.created_at.desc()).all()
    return render_template('manage_payments.html', payments=payments)

@admin_bp.route('/payments/register', methods=['GET', 'POST'])
@admin_required
def register_payment():
    """Registrar pago en efectivo"""
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        amount = request.form.get('amount')
        payment_date = request.form.get('payment_date')
        period_start = request.form.get('period_start')
        period_end = request.form.get('period_end')
        notes = request.form.get('notes', '').strip()
        
        # Validaciones
        if not all([user_id, amount, payment_date, period_start, period_end]):
            flash_error('Todos los campos marcados con * son requeridos')
            return redirect(url_for('admin.register_payment'))
        
        if not ValidationHelper.validate_amount(amount):
            flash_error('El monto debe ser un número válido mayor a 0')
            return redirect(url_for('admin.register_payment'))
        
        try:
            amount_float = float(amount)
            from datetime import datetime
            payment_date_obj = datetime.strptime(payment_date, '%Y-%m-%d')
            period_start_obj = datetime.strptime(period_start, '%Y-%m-%d').date()
            period_end_obj = datetime.strptime(period_end, '%Y-%m-%d').date()
            
            # Crear nuevo pago
            new_payment = Payment(
                user_id=int(user_id),
                amount=amount_float,
                payment_date=payment_date_obj,
                period_start=period_start_obj,
                period_end=period_end_obj,
                payment_method='cash',
                status='approved',
                notes=notes,
                approved_by=session['user_id']
            )
            
            db.session.add(new_payment)
            db.session.commit()
            
            flash_success('Pago registrado exitosamente')
            return redirect(url_for('admin.manage_payments'))
            
        except ValueError as e:
            flash_error('Error en el formato de fechas')
            return redirect(url_for('admin.register_payment'))
    
    users = db.session.query(User).filter_by(role='student', is_active=True).all()
    return render_template('register_payment.html', users=users)

@admin_bp.route('/payments/<int:payment_id>/approve', methods=['POST'])
@admin_required
def approve_payment(payment_id):
    """Aprobar pago"""
    try:
        payment = db.session.get(Payment, payment_id)
        if not payment:
            return jsonify(json_response(False, 'Pago no encontrado'))
        
        payment.approve(session['user_id'])
        db.session.commit()
        
        return jsonify(json_response(True, 'Pago aprobado exitosamente'))
        
    except Exception as e:
        return jsonify(json_response(False, f'Error al aprobar pago: {str(e)}'))

@admin_bp.route('/payments/<int:payment_id>/reject', methods=['POST'])
@admin_required
def reject_payment(payment_id):
    """Rechazar pago"""
    try:
        data = request.get_json()
        reason = data.get('reason', 'Sin motivo especificado')
        
        payment = db.session.get(Payment, payment_id)
        if not payment:
            return jsonify(json_response(False, 'Pago no encontrado'))
        
        payment.reject(session['user_id'], reason)
        db.session.commit()
        
        return jsonify(json_response(True, 'Pago rechazado'))
        
    except Exception as e:
        return jsonify(json_response(False, f'Error al rechazar pago: {str(e)}'))

@admin_bp.route('/reports')
@admin_required
def reports():
    """Reportes y estadísticas"""
    stats = DatabaseManager.get_payment_statistics()
    
    # Pagos por mes (últimos 6 meses)
    from datetime import timedelta
    monthly_payments = db.session.query(
        db.func.strftime('%Y-%m', Payment.payment_date).label('month'),
        db.func.count(Payment.id).label('count'),
        db.func.sum(Payment.amount).label('total')
    ).filter(
        Payment.status == 'approved',
        Payment.payment_date >= datetime.now() - timedelta(days=180)
    ).group_by('month').order_by('month').all()
    
    return render_template('reports.html',
                         stats=stats,
                         monthly_payments=monthly_payments)

@admin_bp.route('/payments/<int:payment_id>/delete', methods=['DELETE'])
@admin_required
def delete_payment(payment_id):
    """Eliminar pago"""
    try:
        payment = db.session.get(Payment, payment_id)
        if not payment:
            return jsonify(json_response(False, 'Pago no encontrado'))
        
        # Eliminar archivo de comprobante si existe
        if payment.receipt_filename:
            from app.utils import delete_file_safely
            delete_file_safely(payment.receipt_filename)
        
        # Eliminar el pago de la base de datos
        db.session.delete(payment)
        db.session.commit()
        
        return jsonify(json_response(True, 'Pago eliminado exitosamente'))
        
    except Exception as e:
        return jsonify(json_response(False, f'Error al eliminar pago: {str(e)}'))

@admin_bp.route('/profile')
@admin_required
def profile():
    """Perfil del administrador"""
    user = DatabaseManager.get_user_by_id(session['user_id'])
    return render_template('admin_profile.html', user=user)
