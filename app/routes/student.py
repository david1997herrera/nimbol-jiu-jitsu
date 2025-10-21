"""
Rutas del estudiante para Nimbol Brazilian Jiu Jitsu
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import User, Payment, DatabaseManager, db
from app.utils import (
    student_required, flash_success, flash_error, flash_warning,
    get_current_date_string, calculate_period_end, ValidationHelper,
    save_uploaded_file, allowed_file
)

student_bp = Blueprint('student', __name__, url_prefix='/student')

@student_bp.route('/dashboard')
@student_required
def dashboard():
    """Dashboard del estudiante"""
    user = DatabaseManager.get_user_by_id(session['user_id'])
    payments = DatabaseManager.get_payments_by_user(user.id)
    
    # Obtener último pago aprobado
    last_payment = None
    if payments:
        for payment in payments:
            if payment.is_approved():
                last_payment = payment
                break
    
    # Verificar si está próximo a vencer
    is_expiring = False
    if last_payment and last_payment.is_expiring_soon(7):
        is_expiring = True
    
    return render_template('student_dashboard.html',
                         user=user,
                         payments=payments,
                         last_payment=last_payment,
                         is_expiring=is_expiring)

@student_bp.route('/payments')
@student_required
def my_payments():
    """Historial de pagos del estudiante"""
    user = DatabaseManager.get_user_by_id(session['user_id'])
    payments = DatabaseManager.get_payments_by_user(user.id)
    
    return render_template('my_payments.html', payments=payments, user=user)

@student_bp.route('/receipt/upload', methods=['GET', 'POST'])
@student_required
def upload_receipt():
    """Subir comprobante de pago"""
    if request.method == 'POST':
        # Validar archivo
        if 'receipt' not in request.files:
            flash_error('No se seleccionó ningún archivo')
            return redirect(request.url)
        
        file = request.files['receipt']
        if file.filename == '':
            flash_error('No se seleccionó ningún archivo')
            return redirect(request.url)
        
        if not allowed_file(file.filename):
            flash_error('Tipo de archivo no permitido. Use: PNG, JPG, JPEG, GIF o PDF')
            return redirect(request.url)
        
        # Obtener datos del formulario
        amount = request.form.get('amount', '').strip()
        payment_date = request.form.get('payment_date', '').strip()
        period_start = request.form.get('period_start', '').strip()
        period_end = request.form.get('period_end', '').strip()
        notes = request.form.get('notes', '').strip()
        
        # Validaciones
        if not all([amount, payment_date, period_start, period_end]):
            flash_error('Todos los campos marcados con * son requeridos')
            return redirect(request.url)
        
        if not ValidationHelper.validate_amount(amount):
            flash_error('El monto debe ser un número válido mayor a 0')
            return redirect(request.url)
        
        try:
            # Guardar archivo
            filename = save_uploaded_file(file)
            if not filename:
                flash_error('Error al guardar el archivo')
                return redirect(request.url)
            
            # Crear registro de pago
            from datetime import datetime
            
            new_payment = Payment(
                user_id=session['user_id'],
                amount=float(amount),
                payment_date=datetime.strptime(payment_date, '%Y-%m-%d'),
                period_start=datetime.strptime(period_start, '%Y-%m-%d').date(),
                period_end=datetime.strptime(period_end, '%Y-%m-%d').date(),
                payment_method='transfer',
                status='pending',
                notes=notes,
                receipt_filename=filename
            )
            
            db.session.add(new_payment)
            db.session.commit()
            
            flash_success('Comprobante subido exitosamente. Esperando aprobación del administrador.')
            return redirect(url_for('student.dashboard'))
            
        except Exception as e:
            flash_error(f'Error al procesar el pago: {str(e)}')
            return redirect(request.url)
    
    return render_template('upload_receipt.html')

@student_bp.route('/profile')
@student_required
def my_profile():
    """Perfil del estudiante"""
    user = DatabaseManager.get_user_by_id(session['user_id'])
    return render_template('my_profile.html', user=user)

@student_bp.route('/profile/update', methods=['POST'])
@student_required
def update_profile():
    """Actualizar perfil del estudiante"""
    try:
        from flask import jsonify
        from app.utils import json_response, ValidationHelper
        
        user = DatabaseManager.get_user_by_id(session['user_id'])
        if not user:
            return jsonify(json_response(False, 'Usuario no encontrado'))
        
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        
        # Validaciones
        if email and not ValidationHelper.validate_email(email):
            return jsonify(json_response(False, 'El formato del email no es válido'))
        
        if phone and not ValidationHelper.validate_phone(phone):
            return jsonify(json_response(False, 'El formato del teléfono no es válido'))
        
        # Verificar si el email ya existe (excepto para el usuario actual)
        if email and email != user.email:
            existing_user = db.session.query(User).filter_by(email=email).first()
            if existing_user and existing_user.id != user.id:
                return jsonify(json_response(False, 'El email ya está registrado'))
        
        # Actualizar datos
        user.email = email
        user.phone = phone
        
        db.session.commit()
        
        return jsonify(json_response(True, 'Perfil actualizado exitosamente'))
        
    except Exception as e:
        return jsonify(json_response(False, f'Error al actualizar perfil: {str(e)}'))
