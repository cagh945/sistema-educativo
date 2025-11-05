"""
Archivo de configuración para el Sistema de Monitoreo Estudiantil
"""

import os
from datetime import timedelta

class Config:
    """Configuración base de la aplicación"""
    
    # Configuración básica de Flask
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-secreta-cambiar-en-produccion-2025'
    
    # Base de datos
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.abspath(os.path.dirname(__file__)), 'database', 'escuela.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración de sesiones
    PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
    SESSION_COOKIE_SECURE = False  # Cambiar a True en producción con HTTPS
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Límites de carga de archivos
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB max
    
    # Configuración de zona horaria
    TIMEZONE = 'America/Bogota'
    
    # Rutas de archivos
    DATA_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data')
    UPLOAD_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'uploads')
    EXPORT_FOLDER = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'exports')
    
    # Configuración de alertas
    ALERTA_FALTAS_CONSECUTIVAS = 3  # Número de faltas para generar alerta
    ALERTA_PROMEDIO_BAJO = 3.5  # Promedio mínimo aceptable
    
    # Configuración de reportes
    LOGO_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'static', 'img', 'logo.png')
    NOMBRE_INSTITUCION = 'Colegio Campestre El Cafetal'
    DIRECCION_INSTITUCION = 'Zona Rural, Colombia'
    TELEFONO_INSTITUCION = '+57 300 123 4567'
    EMAIL_INSTITUCION = 'contacto@colegioelcafetal.edu.co'
    
    # Configuración de modo offline
    OFFLINE_MODE_ENABLED = True
    CACHE_TIMEOUT = 3600  # 1 hora en segundos

class DevelopmentConfig(Config):
    """Configuración para desarrollo"""
    DEBUG = True
    TESTING = False
    
class ProductionConfig(Config):
    """Configuración para producción"""
    DEBUG = False
    TESTING = False
    SESSION_COOKIE_SECURE = True
    
class TestingConfig(Config):
    """Configuración para pruebas"""
    DEBUG = True
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

# Diccionario de configuraciones
config_dict = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

# Configuración de grados y materias
GRADOS = ['Transición', '1°', '2°', '3°', '4°', '5°']

MATERIAS_POR_GRADO = {
    'Transición': ['Lenguaje', 'Matemáticas', 'Ciencias'],
    '1°': ['Lenguaje', 'Matemáticas', 'Ciencias'],
    '2°': ['Lenguaje', 'Matemáticas', 'Ciencias'],
    '3°': ['Lenguaje', 'Sociales', 'Ética'],
    '4°': ['Lenguaje', 'Sociales', 'Ética'],
    '5°': ['Matemáticas', 'Naturales', 'Inglés']
}

# Estados de asistencia
ESTADOS_ASISTENCIA = ['Presente', 'Ausente', 'Justificado']

# Niveles de alerta
NIVELES_ALERTA = {
    'alta': {
        'color': '#F44336',
        'icono': 'exclamation-triangle-fill',
        'descripcion': 'Requiere atención inmediata'
    },
    'media': {
        'color': '#FFC107',
        'icono': 'exclamation-circle-fill',
        'descripcion': 'Requiere seguimiento'
    },
    'baja': {
        'color': '#2196F3',
        'icono': 'info-circle-fill',
        'descripcion': 'Para conocimiento'
    }
}

# Periodos académicos
PERIODOS = [1, 2, 3, 4]

# Umbrales de rendimiento
UMBRALES_RENDIMIENTO = {
    'excelente': {'min': 4.5, 'max': 5.0, 'color': '#4CAF50'},
    'bueno': {'min': 4.0, 'max': 4.49, 'color': '#8BC34A'},
    'aceptable': {'min': 3.5, 'max': 3.99, 'color': '#FFC107'},
    'bajo': {'min': 3.0, 'max': 3.49, 'color': '#FF9800'},
    'deficiente': {'min': 0, 'max': 2.99, 'color': '#F44336'}
}

# Configuración de paginación
ITEMS_POR_PAGINA = 20

# Mensajes de la aplicación
MENSAJES = {
    'login_exitoso': '¡Bienvenido de nuevo!',
    'login_fallido': 'Usuario o contraseña incorrectos',
    'asistencia_guardada': 'Asistencia registrada correctamente',
    'datos_actualizados': 'Datos actualizados correctamente',
    'error_generico': 'Ocurrió un error. Por favor intente nuevamente.',
    'acceso_denegado': 'No tiene permisos para acceder a esta página',
    'sesion_expirada': 'Su sesión ha expirado. Por favor inicie sesión nuevamente.'
}