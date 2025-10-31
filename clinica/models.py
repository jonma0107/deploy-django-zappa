from django.db import models
from django.core.exceptions import ValidationError


class TipoCita(models.Model):
    """Tipos de citas disponibles en la clínica"""
    nombre = models.CharField(max_length=100, unique=True)
    especialidad_requerida = models.CharField(max_length=100)
    duracion_minutos = models.IntegerField(default=30)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Tipo de Cita"
        verbose_name_plural = "Tipos de Citas"
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.especialidad_requerida})"


class Doctor(models.Model):
    """Doctores disponibles en la clínica"""
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    especialidad = models.CharField(max_length=100)
    telefono = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    disponible = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Doctor"
        verbose_name_plural = "Doctores"
        ordering = ['apellido', 'nombre']
    
    def __str__(self):
        return f"Dr. {self.nombre} {self.apellido} - {self.especialidad}"


class Paciente(models.Model):
    """Pacientes de la clínica"""
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    dni = models.CharField(max_length=20, unique=True)
    telefono = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    direccion = models.TextField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Paciente"
        verbose_name_plural = "Pacientes"
        ordering = ['apellido', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} {self.apellido} - {self.dni}"


class Cama(models.Model):
    """Camas disponibles en la clínica"""
    TIPO_CHOICES = [
        ('UCI', 'Unidad de Cuidados Intensivos'),
        ('GENERAL', 'Sala General'),
        ('EMERGENCIA', 'Emergencia'),
        ('PEDIATRIA', 'Pediatría'),
        ('MATERNIDAD', 'Maternidad'),
    ]
    
    numero = models.CharField(max_length=20, unique=True)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    piso = models.IntegerField(default=1)
    sala = models.CharField(max_length=50, blank=True)
    ocupada = models.BooleanField(default=False)
    observaciones = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Cama"
        verbose_name_plural = "Camas"
        ordering = ['piso', 'numero']
    
    def __str__(self):
        estado = "Ocupada" if self.ocupada else "Disponible"
        return f"Cama {self.numero} - {self.get_tipo_display()} - {estado}"


class Cita(models.Model):
    """Citas programadas en la clínica"""
    ESTADO_CHOICES = [
        ('PROGRAMADA', 'Programada'),
        ('CONFIRMADA', 'Confirmada'),
        ('EN_CURSO', 'En Curso'),
        ('COMPLETADA', 'Completada'),
        ('CANCELADA', 'Cancelada'),
        ('NO_ASISTIO', 'No Asistió'),
    ]
    
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name='citas')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, blank=True, related_name='citas')
    tipo_cita = models.ForeignKey(TipoCita, on_delete=models.PROTECT, related_name='citas')
    cama = models.ForeignKey(Cama, on_delete=models.SET_NULL, null=True, blank=True, related_name='citas')
    
    fecha_hora = models.DateTimeField()
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='PROGRAMADA')
    notas = models.TextField(blank=True)
    diagnostico = models.TextField(blank=True)
    tratamiento = models.TextField(blank=True)
    
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Cita"
        verbose_name_plural = "Citas"
        ordering = ['-fecha_hora']
        indexes = [
            models.Index(fields=['fecha_hora']),
            models.Index(fields=['estado']),
        ]
    
    def __str__(self):
        return f"Cita {self.id} - {self.paciente} - {self.fecha_hora.strftime('%Y-%m-%d %H:%M')}"
    
    def clean(self):
        """Validaciones personalizadas"""
        # Validar que el doctor tenga la especialidad requerida
        if self.doctor and self.tipo_cita:
            if self.doctor.especialidad != self.tipo_cita.especialidad_requerida:
                raise ValidationError(
                    f"El doctor {self.doctor} no tiene la especialidad requerida "
                    f"({self.tipo_cita.especialidad_requerida})"
                )
        
        # Validar que el doctor esté disponible
        if self.doctor and not self.doctor.disponible:
            raise ValidationError(f"El doctor {self.doctor} no está disponible")
    
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)
