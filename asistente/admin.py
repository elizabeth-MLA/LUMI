from django.contrib import admin
from .models import (
    Carrera, Oficina, Turno, PeriodoAcademico, 
    Aula, Horario, Conversacion
)

# ========================================
# INLINE ADMINS (Para editar relaciones)
# ========================================

class OficinaInline(admin.TabularInline):
    model = Oficina
    extra = 1
    fields = ('tipo', 'nombre', 'edificio', 'piso', 'telefono', 'horario_atencion')

class TurnoInline(admin.TabularInline):
    model = Turno
    extra = 1
    fields = ('tipo', 'hora_inicio', 'hora_fin')

class PeriodoAcademicoInline(admin.TabularInline):
    model = PeriodoAcademico
    extra = 1
    fields = ('nivel', 'nombre')

class AulaInline(admin.TabularInline):
    model = Aula
    extra = 0
    fields = ('nombre', 'edificio', 'piso', 'tipo', 'capacidad')

class HorarioInline(admin.TabularInline):
    model = Horario
    extra = 1
    fields = ('dia', 'hora_inicio', 'hora_fin', 'curso', 'docente')


# ========================================
# ADMIN: CARRERA
# ========================================
@admin.register(Carrera)
class CarreraAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'siglas', 'facultad', 'tiene_preuniversitario', 'activa', 'fecha_actualizacion')
    list_filter = ('facultad', 'tiene_preuniversitario', 'activa')
    search_fields = ('nombre', 'siglas', 'facultad')
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('nombre', 'siglas', 'facultad', 'descripcion', 'activa')
        }),
        ('Ubicación', {
            'fields': ('edificio', 'direccion', 'google_maps_url', 'imagen_fachada', 'imagen_360')
        }),
        ('Información para Estudiantes Nuevos', {
            'fields': (
                'tiene_preuniversitario',
                'fecha_postulacion_inicio',
                'fecha_postulacion_fin',
                'requisitos_imagen',
                'pagina_oficial'
            ),
            'classes': ('collapse',)
        }),
        ('Malla Curricular', {
            'fields': ('malla_curricular', 'malla_fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [TurnoInline, PeriodoAcademicoInline, OficinaInline]
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)


# ========================================
# ADMIN: OFICINA
# ========================================
@admin.register(Oficina)
class OficinaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'carrera', 'tipo', 'edificio', 'piso', 'telefono')
    list_filter = ('tipo', 'carrera')
    search_fields = ('nombre', 'carrera__nombre', 'edificio')
    
    fieldsets = (
        ('Información General', {
            'fields': ('carrera', 'tipo', 'nombre')
        }),
        ('Ubicación', {
            'fields': ('edificio', 'piso', 'numero_oficina', 'referencia')
        }),
        ('Contacto y Horarios', {
            'fields': ('telefono', 'email', 'horario_atencion')
        }),
        ('Imágenes', {
            'fields': ('imagen', 'imagen_360')
        }),
    )


# ========================================
# ADMIN: TURNO
# ========================================
@admin.register(Turno)
class TurnoAdmin(admin.ModelAdmin):
    list_display = ('carrera', 'tipo', 'hora_inicio', 'hora_fin')
    list_filter = ('tipo', 'carrera')
    ordering = ('carrera', 'hora_inicio')


# ========================================
# ADMIN: PERIODO ACADEMICO
# ========================================
@admin.register(PeriodoAcademico)
class PeriodoAcademicoAdmin(admin.ModelAdmin):
    list_display = ('carrera', 'nivel', 'nombre')
    list_filter = ('carrera',)
    ordering = ('carrera', 'nivel')


# ========================================
# ADMIN: AULA
# ========================================
@admin.register(Aula)
class AulaAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'carrera', 'periodo', 'turno', 'edificio', 'piso', 'tipo', 'capacidad')
    list_filter = ('carrera', 'tipo', 'edificio', 'turno', 'periodo')
    search_fields = ('nombre', 'edificio', 'carrera__nombre')
    
    fieldsets = (
        ('Relaciones', {
            'fields': ('carrera', 'periodo', 'turno')
        }),
        ('Información del Aula', {
            'fields': ('nombre', 'edificio', 'piso', 'capacidad', 'tipo')
        }),
        ('Detalles', {
            'fields': ('descripcion', 'equipamiento', 'imagen')
        }),
    )
    
    inlines = [HorarioInline]


# ========================================
# ADMIN: HORARIO
# ========================================
@admin.register(Horario)
class HorarioAdmin(admin.ModelAdmin):
    list_display = ('curso', 'aula', 'dia', 'hora_inicio', 'hora_fin', 'docente')
    list_filter = ('dia', 'aula__carrera')
    search_fields = ('curso', 'docente', 'aula__nombre')
    ordering = ('dia', 'hora_inicio')


# ========================================
# ADMIN: CONVERSACION (Solo lectura)
# ========================================
@admin.register(Conversacion)
class ConversacionAdmin(admin.ModelAdmin):
    list_display = ('id', 'carrera', 'fecha', 'mensaje_corto', 'ip_usuario')
    list_filter = ('fecha', 'carrera')
    search_fields = ('mensaje_usuario', 'respuesta_bot')
    readonly_fields = ('carrera', 'mensaje_usuario', 'respuesta_bot', 'fecha', 'ip_usuario')
    ordering = ('-fecha',)
    
    def mensaje_corto(self, obj):
        return obj.mensaje_usuario[:50] + '...' if len(obj.mensaje_usuario) > 50 else obj.mensaje_usuario
    mensaje_corto.short_description = 'Mensaje'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False


# ========================================
# PERSONALIZACIÓN DEL ADMIN
# ========================================
admin.site.site_header = "AVUI - Panel de Administración"
admin.site.site_title = "AVUI Admin"
admin.site.index_title = "Gestión del Asistente Virtual Universitario"