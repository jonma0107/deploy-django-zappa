from django.contrib import admin
from .models import TipoCita, Doctor, Paciente, Cama, Cita


@admin.register(TipoCita)
class TipoCitaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'especialidad_requerida', 'duracion_minutos']
    search_fields = ['nombre', 'especialidad_requerida']
    list_filter = ['especialidad_requerida']


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['apellido', 'nombre', 'especialidad', 'disponible', 'telefono', 'email']
    search_fields = ['nombre', 'apellido', 'especialidad']
    list_filter = ['especialidad', 'disponible']
    list_editable = ['disponible']


@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    list_display = ['apellido', 'nombre', 'dni', 'telefono', 'email', 'fecha_registro']
    search_fields = ['nombre', 'apellido', 'dni', 'email']
    list_filter = ['fecha_registro']
    readonly_fields = ['fecha_registro']


@admin.register(Cama)
class CamaAdmin(admin.ModelAdmin):
    list_display = ['numero', 'tipo', 'piso', 'sala', 'ocupada']
    search_fields = ['numero', 'sala']
    list_filter = ['tipo', 'piso', 'ocupada']
    list_editable = ['ocupada']


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    list_display = ['id', 'paciente', 'doctor', 'tipo_cita', 'fecha_hora', 'estado', 'cama']
    search_fields = ['paciente__nombre', 'paciente__apellido', 'doctor__nombre', 'doctor__apellido']
    list_filter = ['estado', 'fecha_hora', 'tipo_cita']
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    autocomplete_fields = ['paciente', 'doctor']
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('paciente', 'doctor', 'tipo_cita', 'cama')
        }),
        ('Detalles de la Cita', {
            'fields': ('fecha_hora', 'estado', 'notas')
        }),
        ('Información Médica', {
            'fields': ('diagnostico', 'tratamiento'),
            'classes': ('collapse',)
        }),
        ('Metadatos', {
            'fields': ('fecha_creacion', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
