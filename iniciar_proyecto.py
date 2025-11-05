#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Script de Inicialización Automática del Proyecto
Sistema de Monitoreo Estudiantil - Colegio Campestre El Cafetal
"""

import os
import sys
import subprocess
from pathlib import Path

# Colores para terminal (compatibilidad Windows/Linux/Mac)
class Colors:
    if sys.platform == 'win32':
        HEADER = OKBLUE = OKCYAN = OKGREEN = WARNING = FAIL = ENDC = BOLD = UNDERLINE = ''
    else:
        HEADER = '\033[95m'
        OKBLUE = '\033[94m'
        OKCYAN = '\033[96m'
        OKGREEN = '\033[92m'
        WARNING = '\033[93m'
        FAIL = '\033[91m'
        ENDC = '\033[0m'
        BOLD = '\033[1m'
        UNDERLINE = '\033[4m'

def print_header(text):
    """Imprimir encabezado con formato"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}")
    print(f"{text:^60}")
    print(f"{'='*60}{Colors.ENDC}\n")

def print_success(text):
    """Imprimir mensaje de éxito"""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")

def print_error(text):
    """Imprimir mensaje de error"""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")

def print_warning(text):
    """Imprimir mensaje de advertencia"""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")

def print_info(text):
    """Imprimir mensaje informativo"""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")

def check_python_version():
    """Verificar versión de Python"""
    print_info("Verificando versión de Python...")
    
    version = sys.version_info
    if version.major == 3 and version.minor >= 9:
        print_success(f"Python {version.major}.{version.minor}.{version.micro} ✓")
        return True
    else:
        print_error(f"Se requiere Python 3.9 o superior. Tienes {version.major}.{version.minor}.{version.micro}")
        return False

def check_pip():
    """Verificar si pip está instalado"""
    print_info("Verificando pip...")
    
    try:
        subprocess.run(['pip', '--version'], check=True, capture_output=True)
        print_success("pip está instalado ✓")
        return True
    except:
        print_error("pip no está instalado")
        return False

def create_directory_structure():
    """Crear estructura de directorios"""
    print_info("Creando estructura de directorios...")
    
    directories = [
        'data',
        'database',
        'static/css',
        'static/js',
        'static/img',
        'templates',
        'exports',
        'uploads',
        'logs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print_success(f"Creado: {directory}/")
    
    return True

def create_env_file():
    """Crear archivo .env si no existe"""
    print_info("Creando archivo .env...")
    
    if not Path('.env').exists():
        env_content = """# Configuración del Sistema
SECRET_KEY=clave-secreta-cambiar-en-produccion
FLASK_APP=app.py
FLASK_ENV=development
DATABASE_URL=sqlite:///database/escuela.db
"""
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        print_success("Archivo .env creado ✓")
    else:
        print_warning("Archivo .env ya existe, se omite")
    
    return True

def create_gitignore():
    """Crear archivo .gitignore"""
    print_info("Creando archivo .gitignore...")
    
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
*.egg-info/
dist/
build/

# Flask
instance/
.webassets-cache

# Base de datos
*.db
*.sqlite
*.sqlite3

# Environment
.env
.env.local

# IDEs
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Uploads y exports
uploads/*
exports/*
!uploads/.gitkeep
!exports/.gitkeep

# Testing
.pytest_cache/
.coverage
htmlcov/
"""
    with open('.gitignore', 'w', encoding='utf-8') as f:
        f.write(gitignore_content)
    print_success("Archivo .gitignore creado ✓")
    
    return True

def check_csv_files():
    """Verificar si existen los archivos CSV"""
    print_info("Verificando archivos CSV...")
    
    required_csvs = [
        'ESTUDIANTES.csv',
        'DOCENTE.csv',
        'calificaciones.csv',
        'asitencia_docentes.csv',
        'dias_lectivos.csv',
        'Rangos_festivos.csv'
    ]
    
    missing = []
    for csv in required_csvs:
        csv_path = Path('data') / csv
        if csv_path.exists():
            print_success(f"Encontrado: {csv}")
        else:
            missing.append(csv)
            print_warning(f"No encontrado: {csv}")
    
    if missing:
        print_warning(f"\nFaltan {len(missing)} archivos CSV en la carpeta data/")
        print_info("Por favor, copia los archivos CSV a la carpeta 'data/' antes de continuar")
        return False
    else:
        print_success("\nTodos los archivos CSV están presentes ✓")
        return True

def install_dependencies():
    """Instalar dependencias desde requirements.txt"""
    print_info("Instalando dependencias...")
    
    if not Path('requirements.txt').exists():
        print_error("No se encontró requirements.txt")
        return False
    
    try:
        print_info("Esto puede tomar unos minutos...")
        result = subprocess.run(
            ['pip', 'install', '-r', 'requirements.txt'],
            check=True,
            capture_output=True,
            text=True
        )
        print_success("Dependencias instaladas correctamente ✓")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Error al instalar dependencias: {e}")
        return False

def migrate_database():
    """Ejecutar migración de base de datos"""
    print_info("Migrando datos a la base de datos...")
    
    try:
        result = subprocess.run(
            ['python', 'app.py', '--migrate'],
            check=True,
            capture_output=True,
            text=True
        )
        print_success("Base de datos migrada correctamente ✓")
        return True
    except subprocess.CalledProcessError as e:
        print_error(f"Error al migrar base de datos: {e}")
        return False

def print_next_steps():
    """Mostrar los próximos pasos"""
    print_header("¡CONFIGURACIÓN COMPLETADA!")
    
    print(f"{Colors.OKGREEN}El proyecto está listo para usar.{Colors.ENDC}\n")
    print(f"{Colors.BOLD}Próximos pasos:{Colors.ENDC}\n")
    print(f"1. Activa el entorno virtual:")
    print(f"   {Colors.OKCYAN}Windows:{Colors.ENDC} venv\\Scripts\\activate")
    print(f"   {Colors.OKCYAN}Mac/Linux:{Colors.ENDC} source venv/bin/activate\n")
    print(f"2. Inicia la aplicación:")
    print(f"   {Colors.OKCYAN}python app.py{Colors.ENDC}\n")
    print(f"3. Abre tu navegador en:")
    print(f"   {Colors.OKCYAN}http://localhost:5000{Colors.ENDC}\n")
    print(f"4. Inicia sesión con:")
    print(f"   {Colors.OKCYAN}Usuario:{Colors.ENDC} admin")
    print(f"   {Colors.OKCYAN}Contraseña:{Colors.ENDC} admin123\n")
    print(f"{Colors.BOLD}¡Buena suerte con tu proyecto! 🚀{Colors.ENDC}\n")

def main():
    """Función principal"""
    print_header("CONFIGURACIÓN DEL PROYECTO")
    print(f"{Colors.BOLD}Sistema de Monitoreo Estudiantil{Colors.ENDC}")
    print(f"{Colors.BOLD}Colegio Campestre El Cafetal{Colors.ENDC}\n")
    
    # Verificaciones preliminares
    if not check_python_version():
        sys.exit(1)
    
    if not check_pip():
        sys.exit(1)
    
    # Crear estructura
    print("\n" + "="*60)
    create_directory_structure()
    
    print("\n" + "="*60)
    create_env_file()
    
    print("\n" + "="*60)
    create_gitignore()
    
    print("\n" + "="*60)
    csv_ok = check_csv_files()
    
    if not csv_ok:
        print_warning("\nAgrega los archivos CSV a la carpeta 'data/' y ejecuta este script nuevamente.")
        sys.exit(1)
    
    # Instalación
    print("\n" + "="*60)
    if not install_dependencies():
        sys.exit(1)
    
    # Migración
    print("\n" + "="*60)
    if csv_ok:
        if not migrate_database():
            print_warning("No se pudo migrar la base de datos automáticamente.")
            print_info("Ejecuta manualmente: python app.py --migrate")
    
    # Finalización
    print_next_steps()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.WARNING}Proceso interrumpido por el usuario.{Colors.ENDC}")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n{Colors.FAIL}Error inesperado: {e}{Colors.ENDC}")
        sys.exit(1)