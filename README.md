# Nimbol Brazilian Jiu Jitsu - Sistema de Gestión de Mensualidades

Sistema web para la gestión de mensualidades de la academia Nimbol Brazilian Jiu Jitsu, desarrollado con Flask y SQLite.

## Características

- **Gestión de Usuarios**: Crear y administrar estudiantes
- **Dashboard Administrativo**: Vista general del sistema para administradores
- **Dashboard de Estudiantes**: Vista personalizada para cada estudiante
- **Gestión de Pagos**: Registro y aprobación de pagos (efectivo y transferencias)
- **Subida de Comprobantes**: Los estudiantes pueden subir comprobantes de pago
- **Control de Vencimientos**: Seguimiento de mensualidades próximas a vencer
- **Reportes**: Estadísticas y reportes de pagos

## Tecnologías Utilizadas

- **Backend**: Python Flask
- **Base de Datos**: SQLite
- **Frontend**: HTML, CSS, Bootstrap 5
- **Iconos**: Font Awesome
- **JavaScript**: Vanilla JS

## Instalación

### Prerrequisitos

- Python 3.7 o superior
- pip (gestor de paquetes de Python)

### Pasos de Instalación

1. **Clonar o descargar el proyecto**
   ```bash
   cd /Users/desarrollotessa/Documents/DH/Nimbol
   ```

2. **Crear entorno virtual**
   ```bash
   python3 -m venv venv
   ```

3. **Activar entorno virtual**
   ```bash
   # En macOS/Linux:
   source venv/bin/activate
   
   # En Windows:
   venv\Scripts\activate
   ```

4. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

5. **Ejecutar la aplicación**
   ```bash
   python app.py
   ```

6. **Acceder a la aplicación**
   - Abrir navegador en: `http://localhost:3004`
   - Usuario admin por defecto:
     - **Usuario**: `admin`
     - **Contraseña**: `admin123`

## Estructura del Proyecto

```
Nimbol/
├── app/                          # Paquete principal de la aplicación
│   ├── __init__.py              # Factory function para crear la app
│   ├── models.py                # Modelos de base de datos
│   ├── utils.py                 # Utilidades y helpers
│   └── routes/                  # Rutas organizadas por funcionalidad
│       ├── main.py              # Rutas principales (index, dashboard)
│       ├── auth.py              # Autenticación (login, logout, perfil)
│       ├── admin.py             # Funcionalidades del administrador
│       └── student.py           # Funcionalidades del estudiante
├── app.py                       # Aplicación principal Flask (refactorizada)
├── app_backup.py                # Backup de la aplicación original
├── config.py                    # Configuración de la aplicación
├── requirements.txt             # Dependencias del proyecto
├── README.md                    # Este archivo
├── REFACTORING.md               # Documentación de la refactorización
├── templates/                   # Plantillas HTML
│   ├── base.html                # Plantilla base
│   ├── index.html               # Página de inicio
│   ├── login.html               # Página de login
│   ├── admin_dashboard.html     # Dashboard del admin
│   ├── student_dashboard.html   # Dashboard del estudiante
│   ├── upload_receipt.html      # Subir comprobante
│   ├── create_user.html         # Crear usuario
│   └── manage_users.html        # Gestionar usuarios
├── static/                      # Archivos estáticos
│   ├── css/
│   │   └── style.css            # Estilos personalizados
│   ├── js/
│   │   └── main.js              # JavaScript principal
│   └── uploads/                 # Comprobantes subidos
└── nimbol.db                    # Base de datos SQLite (se crea automáticamente)
```

## Funcionalidades Principales

### Para Administradores

1. **Dashboard General**
   - Estadísticas de estudiantes activos
   - Pagos pendientes de aprobación
   - Estudiantes próximos a vencer
   - Pagos recientes

2. **Gestión de Usuarios**
   - Crear nuevos estudiantes
   - Ver lista de todos los estudiantes
   - Activar/desactivar cuentas

3. **Gestión de Pagos**
   - Registrar pagos en efectivo
   - Aprobar/rechazar comprobantes de transferencia
   - Ver historial completo de pagos

4. **Reportes**
   - Estadísticas generales
   - Ingresos por período
   - Pagos por mes

### Para Estudiantes

1. **Dashboard Personal**
   - Estado actual de su mensualidad
   - Último pago aprobado
   - Período cubierto
   - Alerta si está próximo a vencer

2. **Subir Comprobantes**
   - Subir comprobantes de transferencia
   - Especificar monto y período
   - Agregar notas adicionales

3. **Historial de Pagos**
   - Ver todos sus pagos
   - Estado de cada pago
   - Descargar comprobantes

## Configuración del Servidor

Para desplegar en el servidor con el certificado SSL wildcard:

1. **Configurar Nginx** (ya configurado según tu descripción)
   ```nginx
   server {
       listen 443 ssl;
       server_name *.agrodev.dev;
       
       ssl_certificate /path/to/wildcard.crt;
       ssl_certificate_key /path/to/wildcard.key;
       
       location / {
           proxy_pass http://localhost:3004;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
   }
   ```

2. **Ejecutar la aplicación**
   ```bash
   python app.py
   ```

3. **Acceder vía subdominio**
   - `https://academia.agrodev.dev` (o el subdominio que prefieras)

## Base de Datos

La aplicación usa SQLite y se crea automáticamente. Las tablas principales son:

- **users**: Información de usuarios (admin y estudiantes)
- **payments**: Registro de todos los pagos

## Seguridad

- Contraseñas hasheadas con Werkzeug
- Sesiones seguras con Flask
- Validación de archivos subidos
- Límite de tamaño de archivos (16MB)

## Desarrollo

Para desarrollo local:

```bash
# Activar modo debug
export FLASK_DEBUG=1
python app.py
```

## Soporte

Para soporte o consultas sobre el sistema, contactar al administrador del sistema.

---

**Nimbol Brazilian Jiu Jitsu** - Sistema de Gestión de Mensualidades  
Desarrollado con ❤️ para la academia
