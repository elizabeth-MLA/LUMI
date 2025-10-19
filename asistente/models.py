from django.db import models
from django.core.validators import URLValidator

# ========================================
# 1. MODELO: CARRERA
# ========================================
class Carrera(models.Model):
    # Información básica
    nombre = models.CharField(max_length=200, verbose_name="Nombre de la Carrera")
    siglas = models.CharField(max_length=20, unique=True, verbose_name="Siglas (Ej: INGCIV)")
    facultad = models.CharField(max_length=200, verbose_name="Facultad")
    descripcion = models.TextField(verbose_name="Descripción")
    
    # Ubicación
    edificio = models.CharField(max_length=100, verbose_name="Edificio/Pabellón")
    direccion = models.CharField(max_length=300, verbose_name="Dirección completa")
    google_maps_url = models.URLField(verbose_name="Enlace Google Maps", blank=True, null=True)
    
    # Imágenes
    imagen_fachada = models.ImageField(upload_to='carreras/fachadas/', verbose_name="Foto del edificio")
    imagen_360 = models.ImageField(upload_to='carreras/360/', verbose_name="Foto 360°", blank=True, null=True)
    
    # Información de ingreso (Para estudiantes nuevos)
    tiene_preuniversitario = models.BooleanField(default=False, verbose_name="¿Tiene preuniversitario?")
    fecha_postulacion_inicio = models.DateField(verbose_name="Inicio de postulación", blank=True, null=True)
    fecha_postulacion_fin = models.DateField(verbose_name="Fin de postulación", blank=True, null=True)
    requisitos_imagen = models.ImageField(upload_to='carreras/requisitos/', verbose_name="Imagen de requisitos", blank=True, null=True)
    pagina_oficial = models.URLField(verbose_name="Página web oficial", blank=True, null=True)
    
    # Malla curricular
    malla_curricular = models.FileField(upload_to='carreras/mallas/', verbose_name="Malla curricular (PDF)", blank=True, null=True)
    malla_fecha_actualizacion = models.DateField(verbose_name="Fecha actualización malla", blank=True, null=True)
    
    # Metadatos
    activa = models.BooleanField(default=True, verbose_name="Carrera activa")
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Carrera"
        verbose_name_plural = "Carreras"
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.siglas})"


# ========================================
# 2. MODELO: OFICINA
# ========================================
class Oficina(models.Model):
    TIPO_OFICINA = [
        ('direccion', 'Dirección de Carrera'),
        ('kardex', 'Kárdex/Registros'),
        ('centro_estudiantes', 'Centro de Estudiantes'),
        ('biblioteca', 'Biblioteca'),
    ]
    
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='oficinas')
    tipo = models.CharField(max_length=30, choices=TIPO_OFICINA, verbose_name="Tipo de oficina")
    nombre = models.CharField(max_length=200, verbose_name="Nombre de la oficina")
    
    # Ubicación específica
    edificio = models.CharField(max_length=100, verbose_name="Edificio")
    piso = models.CharField(max_length=50, verbose_name="Piso")
    numero_oficina = models.CharField(max_length=50, verbose_name="Número de oficina")
    referencia = models.TextField(verbose_name="Referencias para llegar")
    
    # Contacto
    telefono = models.CharField(max_length=20, verbose_name="Teléfono", blank=True, null=True)
    email = models.EmailField(verbose_name="Correo electrónico", blank=True, null=True)
    
    # Horarios
    horario_atencion = models.TextField(verbose_name="Horario de atención")
    
    # Imágenes
    imagen = models.ImageField(upload_to='oficinas/', verbose_name="Foto de la oficina")
    imagen_360 = models.ImageField(upload_to='oficinas/360/', verbose_name="Foto 360°", blank=True, null=True)
    
    class Meta:
        verbose_name = "Oficina"
        verbose_name_plural = "Oficinas"
        ordering = ['carrera', 'tipo']
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.carrera.siglas}"


# ========================================
# 3. MODELO: TURNO
# ========================================
class Turno(models.Model):
    TIPO_TURNO = [
        ('manana', 'Mañana'),
        ('tarde', 'Tarde'),
        ('noche', 'Noche'),
    ]
    
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='turnos')
    tipo = models.CharField(max_length=20, choices=TIPO_TURNO, verbose_name="Turno")
    hora_inicio = models.TimeField(verbose_name="Hora de inicio")
    hora_fin = models.TimeField(verbose_name="Hora de fin")
    descripcion = models.TextField(verbose_name="Descripción", blank=True, null=True)
    
    class Meta:
        verbose_name = "Turno"
        verbose_name_plural = "Turnos"
        ordering = ['carrera', 'hora_inicio']
        unique_together = ['carrera', 'tipo']
    
    def __str__(self):
        return f"{self.carrera.siglas} - {self.get_tipo_display()} ({self.hora_inicio}-{self.hora_fin})"


# ========================================
# 4. MODELO: SEMESTRE/AÑO
# ========================================
class PeriodoAcademico(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='periodos')
    nivel = models.IntegerField(verbose_name="Semestre/Año (1, 2, 3...)")
    nombre = models.CharField(max_length=100, verbose_name="Nombre (Ej: Primer Semestre, Segundo Año)")
    
    class Meta:
        verbose_name = "Período Académico"
        verbose_name_plural = "Períodos Académicos"
        ordering = ['carrera', 'nivel']
        unique_together = ['carrera', 'nivel']
    
    def __str__(self):
        return f"{self.carrera.siglas} - {self.nombre}"


# ========================================
# 5. MODELO: AULA
# ========================================
class Aula(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.CASCADE, related_name='aulas')
    periodo = models.ForeignKey(PeriodoAcademico, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Período académico")
    turno = models.ForeignKey(Turno, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Turno")
    
    # Información del aula
    nombre = models.CharField(max_length=100, verbose_name="Nombre del aula (Ej: Aula 301)")
    edificio = models.CharField(max_length=100, verbose_name="Edificio")
    piso = models.CharField(max_length=50, verbose_name="Piso")
    capacidad = models.IntegerField(verbose_name="Capacidad de estudiantes", blank=True, null=True)
    tipo = models.CharField(max_length=50, verbose_name="Tipo (Aula, Laboratorio, Taller)", default="Aula")
    
    # Descripción y equipamiento
    descripcion = models.TextField(verbose_name="Descripción del aula", blank=True, null=True)
    equipamiento = models.TextField(verbose_name="Equipamiento disponible", blank=True, null=True)
    
    # Imagen
    imagen = models.ImageField(upload_to='aulas/', verbose_name="Foto del aula", blank=True, null=True)
    
    class Meta:
        verbose_name = "Aula"
        verbose_name_plural = "Aulas"
        ordering = ['carrera', 'edificio', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} - {self.carrera.siglas}"


# ========================================
# 6. MODELO: HORARIO DE CLASES
# ========================================
class Horario(models.Model):
    DIAS_SEMANA = [
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miercoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sabado', 'Sábado'),
    ]
    
    aula = models.ForeignKey(Aula, on_delete=models.CASCADE, related_name='horarios')
    dia = models.CharField(max_length=20, choices=DIAS_SEMANA, verbose_name="Día de la semana")
    hora_inicio = models.TimeField(verbose_name="Hora de inicio")
    hora_fin = models.TimeField(verbose_name="Hora de fin")
    
    curso = models.CharField(max_length=200, verbose_name="Nombre del curso")
    docente = models.CharField(max_length=200, verbose_name="Docente", blank=True, null=True)
    
    class Meta:
        verbose_name = "Horario"
        verbose_name_plural = "Horarios"
        ordering = ['aula', 'dia', 'hora_inicio']
    
    def __str__(self):
        return f"{self.curso} - {self.get_dia_display()} ({self.hora_inicio}-{self.hora_fin})"


# ========================================
# 7. MODELO: CONVERSACIONES (Para analítica)
# ========================================
class Conversacion(models.Model):
    carrera = models.ForeignKey(Carrera, on_delete=models.SET_NULL, null=True, blank=True, related_name='conversaciones')
    mensaje_usuario = models.TextField(verbose_name="Mensaje del usuario")
    respuesta_bot = models.TextField(verbose_name="Respuesta del bot")
    fecha = models.DateTimeField(auto_now_add=True, verbose_name="Fecha y hora")
    ip_usuario = models.GenericIPAddressField(verbose_name="IP del usuario", blank=True, null=True)
    
    class Meta:
        verbose_name = "Conversación"
        verbose_name_plural = "Conversaciones"
        ordering = ['-fecha']
    
    def __str__(self):
        return f"Conversación {self.id} - {self.fecha.strftime('%Y-%m-%d %H:%M')}"