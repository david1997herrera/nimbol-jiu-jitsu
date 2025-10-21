"""
Modelos de base de datos para Nimbol Brazilian Jiu Jitsu
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """Modelo de usuario"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(120), nullable=False)
    full_name = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='student')  # 'admin' o 'student'
    phone = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relaciones
    payments = db.relationship('Payment', foreign_keys='Payment.user_id', backref='student', lazy=True)
    approved_payments = db.relationship('Payment', foreign_keys='Payment.approved_by', backref='approver', lazy=True)
    
    def __repr__(self):
        return f'<User {self.username}>'
    
    def set_password(self, password):
        """Establecer contraseña hasheada"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verificar contraseña"""
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        """Verificar si es administrador"""
        return self.role == 'admin'
    
    def is_student(self):
        """Verificar si es estudiante"""
        return self.role == 'student'
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'role': self.role,
            'phone': self.phone,
            'created_at': self.created_at.isoformat(),
            'is_active': self.is_active
        }

class Payment(db.Model):
    """Modelo de pago"""
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    amount = db.Column(db.Float, nullable=False)
    payment_date = db.Column(db.DateTime, nullable=False, index=True)
    period_start = db.Column(db.Date, nullable=False)
    period_end = db.Column(db.Date, nullable=False, index=True)
    payment_method = db.Column(db.String(50), nullable=False)  # 'cash', 'transfer'
    status = db.Column(db.String(20), default='pending', index=True)  # 'pending', 'approved', 'rejected'
    notes = db.Column(db.Text)
    receipt_filename = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    approved_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Índices compuestos para consultas frecuentes
    __table_args__ = (
        db.Index('idx_user_status', 'user_id', 'status'),
        db.Index('idx_status_date', 'status', 'created_at'),
        db.Index('idx_period_end', 'period_end'),
    )
    
    def __repr__(self):
        return f'<Payment {self.id} - {self.amount}>'
    
    def is_approved(self):
        """Verificar si está aprobado"""
        return self.status == 'approved'
    
    def is_pending(self):
        """Verificar si está pendiente"""
        return self.status == 'pending'
    
    def is_rejected(self):
        """Verificar si está rechazado"""
        return self.status == 'rejected'
    
    def is_expired(self):
        """Verificar si el período ha expirado"""
        return self.period_end < datetime.now().date()
    
    def is_expiring_soon(self, days=7):
        """Verificar si está próximo a vencer"""
        from datetime import timedelta
        return self.period_end < datetime.now().date() + timedelta(days=days)
    
    def approve(self, approved_by_user_id, notes=None):
        """Aprobar el pago"""
        self.status = 'approved'
        self.approved_by = approved_by_user_id
        if notes:
            self.notes = notes
    
    def reject(self, approved_by_user_id, reason):
        """Rechazar el pago"""
        self.status = 'rejected'
        self.approved_by = approved_by_user_id
        self.notes = f"Rechazado: {reason}"
    
    def to_dict(self):
        """Convertir a diccionario"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'amount': self.amount,
            'payment_date': self.payment_date.isoformat(),
            'period_start': self.period_start.isoformat(),
            'period_end': self.period_end.isoformat(),
            'payment_method': self.payment_method,
            'status': self.status,
            'notes': self.notes,
            'receipt_filename': self.receipt_filename,
            'created_at': self.created_at.isoformat(),
            'approved_by': self.approved_by
        }

class DatabaseManager:
    """Gestor de base de datos"""
    
    @staticmethod
    def create_tables():
        """Crear todas las tablas"""
        db.create_all()
    
    @staticmethod
    def get_db():
        """Obtener instancia de la base de datos"""
        return db
    
    @staticmethod
    def create_admin_user():
        """Crear usuario administrador por defecto"""
        admin = db.session.query(User).filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@nimbol.com',
                full_name='Administrador',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print("Usuario admin creado - Usuario: admin, Contraseña: admin123")
        return admin
    
    @staticmethod
    def get_user_by_id(user_id):
        """Obtener usuario por ID"""
        return db.session.get(User, user_id)
    
    @staticmethod
    def get_user_by_username(username):
        """Obtener usuario por nombre de usuario"""
        return db.session.query(User).filter_by(username=username).first()
    
    @staticmethod
    def get_active_students():
        """Obtener estudiantes activos"""
        return db.session.query(User).filter_by(role='student', is_active=True).all()
    
    @staticmethod
    def get_payments_by_user(user_id):
        """Obtener pagos de un usuario"""
        return db.session.query(Payment).filter_by(user_id=user_id).order_by(Payment.created_at.desc()).all()
    
    @staticmethod
    def get_recent_payments(limit=5):
        """Obtener pagos recientes"""
        return db.session.query(Payment).order_by(Payment.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def get_pending_payments():
        """Obtener pagos pendientes"""
        return db.session.query(Payment).filter_by(status='pending').all()
    
    @staticmethod
    def get_expiring_students(days=5):
        """Obtener estudiantes próximos a vencer"""
        from datetime import timedelta
        return db.session.query(User).join(Payment, User.id == Payment.user_id).filter(
            User.role == 'student',
            User.is_active == True,
            Payment.status == 'approved'
        ).filter(
            Payment.period_end < datetime.now().date() + timedelta(days=days)
        ).distinct().all()
    
    @staticmethod
    def get_payment_statistics():
        """Obtener estadísticas de pagos"""
        total_students = db.session.query(User).filter_by(role='student', is_active=True).count()
        total_payments = db.session.query(Payment).filter_by(status='approved').count()
        total_revenue = db.session.query(db.func.sum(Payment.amount)).filter_by(status='approved').scalar() or 0
        pending_payments = db.session.query(Payment).filter_by(status='pending').count()
        
        return {
            'total_students': total_students,
            'total_payments': total_payments,
            'total_revenue': total_revenue,
            'pending_payments': pending_payments
        }
