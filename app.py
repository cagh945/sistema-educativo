"""
Sistema de Monitoreo Estudiantil - Colegio Campestre El Cafetal
Bootcamp Talento Tech 2025
"""

from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import pandas as pd
import os
from io import BytesIO

# Configuración de la aplicación
app = Flask(__name__)
app.config['SECRET_KEY'] = 'tu-clave-secreta-aqui-cambiar-en-produccion'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database/escuela.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# ==================== MODELOS DE BASE DE DATOS ====================

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    rol = db.Column(db.String(20), nullable=False)  # 'admin' o 'docente'
    email = db.Column(db.String(100))
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Estudiante(db.Model):
    __tablename__ = 'estudiantes'
    id = db.Column(db.Integer, primary_key=True)
    id_est = db.Column(db.String(10), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    grado = db.Column(db.String(20), nullable=False)
    edad = db.Column(db.Integer)
    genero = db.Column(db.String(1))
    id_docente = db.Column(db.String(10), nullable=False)
    promedio_anual = db.Column(db.Float, default=0.0)
    
    # Relaciones
    asistencias = db.relationship('AsistenciaEstudiante', backref='estudiante', lazy=True)
    calificaciones = db.relationship('Calificacion', backref='estudiante', lazy=True)

class Docente(db.Model):
    __tablename__ = 'docentes'
    id = db.Column(db.Integer, primary_key=True)
    id_docente = db.Column(db.String(10), unique=True, nullable=False)
    nombre = db.Column(db.String(100), nullable=False)
    grados = db.Column(db.String(50))
    materias = db.Column(db.String(200))
    email = db.Column(db.String(100))
    promedio_docente = db.Column(db.Float, default=0.0)
    
    # Relaciones
    asistencias = db.relationship('AsistenciaDocente', backref='docente', lazy=True)

class AsistenciaEstudiante(db.Model):
    __tablename__ = 'asistencia_estudiantes'
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False)
    id_est = db.Column(db.String(10), db.ForeignKey('estudiantes.id_est'), nullable=False)
    estado = db.Column(db.String(20), nullable=False)  # Presente, Ausente, Justificado
    observaciones = db.Column(db.Text)
    registrado_por = db.Column(db.String(50))
    
    __table_args__ = (db.UniqueConstraint('fecha', 'id_est', name='_fecha_estudiante_uc'),)

class AsistenciaDocente(db.Model):
    __tablename__ = 'asistencia_docentes'
    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column(db.Date, nullable=False)
    id_docente = db.Column(db.String(10), db.ForeignKey('docentes.id_docente'), nullable=False)
    estado = db.Column(db.String(20), nullable=False)

class Calificacion(db.Model):
    __tablename__ = 'calificaciones'
    id = db.Column(db.Integer, primary_key=True)
    id_est = db.Column(db.String(10), db.ForeignKey('estudiantes.id_est'), nullable=False)
    id_docente = db.Column(db.String(10), nullable=False)
    grado = db.Column(db.String(20), nullable=False)
    materia = db.Column(db.String(50), nullable=False)
    periodo = db.Column(db.Integer, nullable=False)
    nota = db.Column(db.Float, nullable=False)

class Alerta(db.Model):
    __tablename__ = 'alertas'
    id = db.Column(db.Integer, primary_key=True)
    id_est = db.Column(db.String(10), db.ForeignKey('estudiantes.id_est'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # 'asistencia', 'rendimiento'
    nivel = db.Column(db.String(20), nullable=False)  # 'alta', 'media', 'baja'
    mensaje = db.Column(db.Text, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=datetime.now)
    resuelta = db.Column(db.Boolean, default=False)

# ==================== CARGA DE USUARIO ====================

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ==================== RUTAS DE AUTENTICACIÓN ====================

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = Usuario.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('¡Bienvenido de nuevo!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Usuario o contraseña incorrectos', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Has cerrado sesión correctamente', 'info')
    return redirect(url_for('login'))

# ==================== DASHBOARD ====================

@app.route('/dashboard')
@login_required
def dashboard():
    # Estadísticas generales
    total_estudiantes = Estudiante.query.count()
    total_docentes = Docente.query.count()
    
    # Asistencia de hoy
    hoy = datetime.now().date()
    asistencia_hoy = AsistenciaEstudiante.query.filter_by(fecha=hoy).all()
    presentes_hoy = sum(1 for a in asistencia_hoy if a.estado == 'Presente')
    
    # Alertas activas
    alertas_activas = Alerta.query.filter_by(resuelta=False).count()
    
    # Promedio general del colegio
    promedio_general = db.session.query(db.func.avg(Estudiante.promedio_anual)).scalar() or 0
    
    # Gráfica de rendimiento por grado
    rendimiento_grados = db.session.query(
        Estudiante.grado,
        db.func.avg(Estudiante.promedio_anual).label('promedio')
    ).group_by(Estudiante.grado).all()
    
    # Estudiantes con bajo rendimiento (promedio < 3.5)
    estudiantes_riesgo = Estudiante.query.filter(Estudiante.promedio_anual < 3.5).count()
    
    return render_template('dashboard.html',
                         total_estudiantes=total_estudiantes,
                         total_docentes=total_docentes,
                         presentes_hoy=presentes_hoy,
                         alertas_activas=alertas_activas,
                         promedio_general=round(promedio_general, 2),
                         rendimiento_grados=rendimiento_grados,
                         estudiantes_riesgo=estudiantes_riesgo)

# ==================== ASISTENCIA ====================

@app.route('/asistencia', methods=['GET', 'POST'])
@login_required
def asistencia():
    if request.method == 'POST':
        fecha_str = request.form.get('fecha')
        fecha = datetime.strptime(fecha_str, '%Y-%m-%d').date()
        
        # Obtener estudiantes según el rol del docente
        if current_user.rol == 'admin':
            estudiantes = Estudiante.query.all()
        else:
            # Buscar el docente actual
            docente = Docente.query.filter_by(email=current_user.email).first()
            if docente:
                estudiantes = Estudiante.query.filter_by(id_docente=docente.id_docente).all()
            else:
                estudiantes = []
        
        # Registrar asistencia
        for est in estudiantes:
            estado = request.form.get(f'asistencia_{est.id_est}', 'Ausente')
            
            # Verificar si ya existe registro
            asistencia_existente = AsistenciaEstudiante.query.filter_by(
                fecha=fecha, id_est=est.id_est
            ).first()
            
            if asistencia_existente:
                asistencia_existente.estado = estado
            else:
                nueva_asistencia = AsistenciaEstudiante(
                    fecha=fecha,
                    id_est=est.id_est,
                    estado=estado,
                    registrado_por=current_user.username
                )
                db.session.add(nueva_asistencia)
        
        db.session.commit()
        
        # Verificar alertas de asistencia
        verificar_alertas_asistencia()
        
        flash('Asistencia registrada correctamente', 'success')
        return redirect(url_for('asistencia'))
    
    # GET request
    fecha_actual = datetime.now().date()
    
    # Obtener estudiantes según rol
    if current_user.rol == 'admin':
        estudiantes = Estudiante.query.all()
    else:
        docente = Docente.query.filter_by(email=current_user.email).first()
        if docente:
            estudiantes = Estudiante.query.filter_by(id_docente=docente.id_docente).all()
        else:
            estudiantes = []
    
    # Obtener asistencia del día si existe
    asistencia_hoy = {}
    for est in estudiantes:
        asist = AsistenciaEstudiante.query.filter_by(
            fecha=fecha_actual, id_est=est.id_est
        ).first()
        if asist:
            asistencia_hoy[est.id_est] = asist.estado
    
    return render_template('asistencia.html',
                         estudiantes=estudiantes,
                         fecha_actual=fecha_actual,
                         asistencia_hoy=asistencia_hoy)

# ==================== ESTUDIANTES ====================

@app.route('/estudiantes')
@login_required
def estudiantes():
    # Filtros
    grado_filtro = request.args.get('grado', 'Todos')
    busqueda = request.args.get('busqueda', '')
    
    query = Estudiante.query
    
    if grado_filtro != 'Todos':
        query = query.filter_by(grado=grado_filtro)
    
    if busqueda:
        query = query.filter(Estudiante.nombre.like(f'%{busqueda}%'))
    
    estudiantes_list = query.all()
    
    # Obtener grados únicos para el filtro
    grados = db.session.query(Estudiante.grado).distinct().all()
    grados = [g[0] for g in grados]
    
    return render_template('estudiantes.html',
                         estudiantes=estudiantes_list,
                         grados=grados,
                         grado_filtro=grado_filtro)

@app.route('/estudiante/<id_est>')
@login_required
def detalle_estudiante(id_est):
    estudiante = Estudiante.query.filter_by(id_est=id_est).first_or_404()
    
    # Obtener calificaciones por materia
    calificaciones = Calificacion.query.filter_by(id_est=id_est).all()
    
    # Calcular asistencia
    total_dias = AsistenciaEstudiante.query.filter_by(id_est=id_est).count()
    dias_presentes = AsistenciaEstudiante.query.filter_by(
        id_est=id_est, estado='Presente'
    ).count()
    porcentaje_asistencia = (dias_presentes / total_dias * 100) if total_dias > 0 else 0
    
    # Alertas del estudiante
    alertas = Alerta.query.filter_by(id_est=id_est, resuelta=False).all()
    
    return render_template('detalle_estudiante.html',
                         estudiante=estudiante,
                         calificaciones=calificaciones,
                         porcentaje_asistencia=round(porcentaje_asistencia, 1),
                         alertas=alertas)

# ==================== REPORTES ====================

@app.route('/reportes')
@login_required
def reportes():
    return render_template('reportes.html')

@app.route('/reportes/exportar_excel', methods=['POST'])
@login_required
def exportar_excel():
    tipo_reporte = request.form.get('tipo', 'estudiantes')
    
    if tipo_reporte == 'estudiantes':
        estudiantes_list = Estudiante.query.all()
        data = [{
            'ID': e.id_est,
            'Nombre': e.nombre,
            'Grado': e.grado,
            'Edad': e.edad,
            'Promedio': e.promedio_anual
        } for e in estudiantes_list]
        df = pd.DataFrame(data)
        nombre_archivo = 'estudiantes.xlsx'
    
    elif tipo_reporte == 'asistencia':
        fecha_inicio = request.form.get('fecha_inicio')
        fecha_fin = request.form.get('fecha_fin')
        
        asistencias = AsistenciaEstudiante.query.filter(
            AsistenciaEstudiante.fecha.between(fecha_inicio, fecha_fin)
        ).all()
        
        data = [{
            'Fecha': a.fecha.strftime('%Y-%m-%d'),
            'Estudiante': a.estudiante.nombre,
            'Grado': a.estudiante.grado,
            'Estado': a.estado
        } for a in asistencias]
        df = pd.DataFrame(data)
        nombre_archivo = f'asistencia_{fecha_inicio}_a_{fecha_fin}.xlsx'
    
    # Crear archivo Excel en memoria
    output = BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='Reporte')
    output.seek(0)
    
    return send_file(output,
                    download_name=nombre_archivo,
                    as_attachment=True,
                    mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

# ==================== ALERTAS ====================

@app.route('/alertas')
@login_required
def alertas():
    alertas_list = Alerta.query.filter_by(resuelta=False).order_by(Alerta.fecha_creacion.desc()).all()
    return render_template('alertas.html', alertas=alertas_list)

@app.route('/alertas/resolver/<int:alerta_id>', methods=['POST'])
@login_required
def resolver_alerta(alerta_id):
    alerta = Alerta.query.get_or_404(alerta_id)
    alerta.resuelta = True
    db.session.commit()
    flash('Alerta resuelta correctamente', 'success')
    return redirect(url_for('alertas'))

def verificar_alertas_asistencia():
    """Verifica y crea alertas para estudiantes con faltas consecutivas"""
    estudiantes = Estudiante.query.all()
    fecha_actual = datetime.now().date()
    
    for est in estudiantes:
        # Obtener últimas 3 asistencias
        ultimas_asistencias = AsistenciaEstudiante.query.filter_by(
            id_est=est.id_est
        ).order_by(AsistenciaEstudiante.fecha.desc()).limit(3).all()
        
        # Verificar 3 faltas consecutivas
        if len(ultimas_asistencias) >= 3:
            todas_ausentes = all(a.estado == 'Ausente' for a in ultimas_asistencias)
            
            if todas_ausentes:
                # Verificar si ya existe alerta activa
                alerta_existente = Alerta.query.filter_by(
                    id_est=est.id_est,
                    tipo='asistencia',
                    resuelta=False
                ).first()
                
                if not alerta_existente:
                    nueva_alerta = Alerta(
                        id_est=est.id_est,
                        tipo='asistencia',
                        nivel='alta',
                        mensaje=f'{est.nombre} tiene 3 faltas consecutivas'
                    )
                    db.session.add(nueva_alerta)
    
    db.session.commit()

# ==================== MIGRACIÓN DE DATOS ====================

def migrar_datos_csv():
    """Importa datos desde archivos CSV"""
    print("🔄 Iniciando migración de datos...")
    
    # Limpiar tablas existentes
    db.drop_all()
    db.create_all()
    
    # Importar docentes
    print("📚 Importando docentes...")
    df_docentes = pd.read_csv('data/DOCENTE.csv', sep=';', encoding='utf-8')
    for _, row in df_docentes.iterrows():
        docente = Docente(
            id_docente=row['id_docente'],
            nombre=row['nombre_docente'],
            grados=row['grados'],
            materias=row['materias'],
            email=row['email']
        )
        db.session.add(docente)
        
        # Crear usuario para el docente
        usuario = Usuario(
            username=row['id_docente'],
            nombre=row['nombre_docente'],
            rol='docente',
            email=row['email']
        )
        usuario.set_password('docente123')
        db.session.add(usuario)
    
    # Importar estudiantes
    print("👨‍🎓 Importando estudiantes...")
    df_estudiantes = pd.read_csv('data/ESTUDIANTES.csv', sep=';', encoding='utf-8')
    df_promedios = pd.read_csv('data/Promedio_estudiante_global.csv', sep=';', encoding='utf-8', decimal=',')
    
    promedios_dict = dict(zip(df_promedios['id_est'], df_promedios['promedio_anual']))
    
    for _, row in df_estudiantes.iterrows():
        estudiante = Estudiante(
            id_est=row['id_est'],
            nombre=row['nombre_estudiante'],
            grado=row['grado'],
            id_docente=row['id_docente'],
            edad=row['edad'],
            genero=row['genero'],
            promedio_anual=float(str(promedios_dict.get(row['id_est'], 0)).replace(',', '.'))
        )
        db.session.add(estudiante)
    
    # Importar calificaciones
    print("📝 Importando calificaciones...")
    df_calificaciones = pd.read_csv('data/calificaciones.csv', sep=';', encoding='utf-8', decimal=',')
    for _, row in df_calificaciones.iterrows():
        calificacion = Calificacion(
            id_est=row['id_est'],
            id_docente=row['id_docente'],
            grado=row['grado'],
            materia=row['materia'],
            periodo=row['periodo'],
            nota=float(str(row['nota']).replace(',', '.'))
        )
        db.session.add(calificacion)
    
    # Importar asistencia docentes
    print("📅 Importando asistencia docentes...")
    df_asist_doc = pd.read_csv('data/asitencia_docentes.csv', sep=';', encoding='utf-8')
    for _, row in df_asist_doc.iterrows():
        asistencia = AsistenciaDocente(
            fecha=datetime.strptime(row['fecha'], '%Y-%m-%d').date(),
            id_docente=row['id_docente'],
            estado=row['estado']
        )
        db.session.add(asistencia)
    
    # Crear usuario administrador
    admin = Usuario(
        username='admin',
        nombre='Administrador',
        rol='admin',
        email='admin@rural.edu'
    )
    admin.set_password('admin123')
    db.session.add(admin)
    
    db.session.commit()
    print("✅ Migración completada exitosamente!")

# ==================== INICIALIZACIÓN ====================

if __name__ == '__main__':
    import sys
    
    # Crear directorio de base de datos si no existe
    os.makedirs('database', exist_ok=True)
    
    if '--migrate' in sys.argv:
        with app.app_context():
            migrar_datos_csv()
    else:
        # Crear tablas si no existen
        with app.app_context():
            db.create_all()
        
        print("🚀 Sistema iniciado en http://127.0.0.1:5000")
        print("👤 Usuario: admin | Contraseña: admin123")
        app.run(debug=True, host='0.0.0.0', port=5000)

@app.route('/reportes/generar_pdf', methods=['POST'])
@login_required
def generar_pdf():
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from reportlab.lib import colors
    from reportlab.platypus import Table, TableStyle
    from io import BytesIO
    
    tipo = request.form.get('tipo')
    buffer = BytesIO()
    
    # Crear PDF
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Header
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, "Colegio Campestre El Cafetal")
    c.setFont("Helvetica", 12)
    c.drawString(50, height - 70, f"Reporte de {tipo.title()}")
    c.drawString(50, height - 90, f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    
    # Línea separadora
    c.line(50, height - 100, width - 50, height - 100)
    
    y_position = height - 130
    
    if tipo == 'estudiantes':
        grado = request.form.get('grado', 'Todos')
        
        # Consultar estudiantes
        if grado == 'Todos':
            estudiantes = Estudiante.query.all()
        else:
            estudiantes = Estudiante.query.filter_by(grado=grado).all()
        
        # Título
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, f"Lista de Estudiantes - {grado}")
        y_position -= 30
        
        # Datos para la tabla
        data = [['ID', 'Nombre', 'Grado', 'Promedio']]
        for est in estudiantes[:20]:  # Primeros 20
            data.append([
                est.id_est,
                est.nombre[:30],
                est.grado,
                f"{est.promedio_anual:.2f}"
            ])
        
        # Crear tabla
        table = Table(data, colWidths=[60, 250, 60, 80])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.green),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        table.wrapOn(c, width, height)
        table.drawOn(c, 50, y_position - len(data) * 20)
        
    elif tipo == 'asistencia':
        fecha_inicio = request.form.get('fecha_inicio')
        fecha_fin = request.form.get('fecha_fin')
        
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, y_position, f"Asistencia: {fecha_inicio} a {fecha_fin}")
        y_position -= 30
        
        # Consultar asistencias
        asistencias = AsistenciaEstudiante.query.filter(
            AsistenciaEstudiante.fecha.between(fecha_inicio, fecha_fin)
        ).all()
        
        total = len(asistencias)
        presentes = sum(1 for a in asistencias if a.estado == 'Presente')
        porcentaje = (presentes / total * 100) if total > 0 else 0
        
        c.setFont("Helvetica", 12)
        c.drawString(50, y_position, f"Total registros: {total}")
        c.drawString(50, y_position - 20, f"Presentes: {presentes} ({porcentaje:.1f}%)")
        c.drawString(50, y_position - 40, f"Ausentes: {total - presentes}")
    
    # Footer
    c.setFont("Helvetica", 8)
    c.drawString(50, 30, f"Generado por: {current_user.nombre}")
    c.drawString(width - 150, 30, "Colegio El Cafetal - 2025")
    
    c.save()
    buffer.seek(0)
    
    return send_file(
        buffer,
        download_name=f'reporte_{tipo}_{datetime.now().strftime("%Y%m%d")}.pdf',
        as_attachment=True,
        mimetype='application/pdf'
    )

@app.route('/estudiante/<id_est>')
@login_required
def detalle_estudiante(id_est):
    estudiante = Estudiante.query.filter_by(id_est=id_est).first_or_404()
    
    # Obtener calificaciones
    calificaciones = Calificacion.query.filter_by(id_est=id_est).all()
    
    # Calcular asistencia
    total_dias = AsistenciaEstudiante.query.filter_by(id_est=id_est).count()
    dias_presentes = AsistenciaEstudiante.query.filter_by(
        id_est=id_est, estado='Presente'
    ).count()
    porcentaje_asistencia = (dias_presentes / total_dias * 100) if total_dias > 0 else 0
    
    # Alertas del estudiante
    alertas = Alerta.query.filter_by(id_est=id_est, resuelta=False).all()
    
    return render_template('detalle_estudiante.html',
                         estudiante=estudiante,
                         calificaciones=calificaciones,
                         porcentaje_asistencia=round(porcentaje_asistencia, 1),
                         alertas=alertas)