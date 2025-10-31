from rest_framework import serializers
from .models import TipoCita, Doctor, Paciente, Cama, Cita


class TipoCitaSerializer(serializers.ModelSerializer):
    """Serializer para TipoCita"""
    
    class Meta:
        model = TipoCita
        fields = ['id', 'nombre', 'especialidad_requerida', 'duracion_minutos', 'descripcion']


class DoctorSerializer(serializers.ModelSerializer):
    """Serializer para Doctor"""
    nombre_completo = serializers.SerializerMethodField()
    
    class Meta:
        model = Doctor
        fields = ['id', 'nombre', 'apellido', 'nombre_completo', 'especialidad', 
                  'telefono', 'email', 'disponible']
    
    def get_nombre_completo(self, obj):
        return f"Dr. {obj.nombre} {obj.apellido}"


class PacienteSerializer(serializers.ModelSerializer):
    """Serializer para Paciente"""
    nombre_completo = serializers.SerializerMethodField()
    
    class Meta:
        model = Paciente
        fields = ['id', 'nombre', 'apellido', 'nombre_completo', 'dni', 
                  'telefono', 'email', 'fecha_nacimiento', 'direccion', 'fecha_registro']
        read_only_fields = ['fecha_registro']
    
    def get_nombre_completo(self, obj):
        return f"{obj.nombre} {obj.apellido}"


class CamaSerializer(serializers.ModelSerializer):
    """Serializer para Cama"""
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    
    class Meta:
        model = Cama
        fields = ['id', 'numero', 'tipo', 'tipo_display', 'piso', 
                  'sala', 'ocupada', 'observaciones']


class CitaSerializer(serializers.ModelSerializer):
    """Serializer para Cita con información detallada"""
    paciente_info = PacienteSerializer(source='paciente', read_only=True)
    doctor_info = DoctorSerializer(source='doctor', read_only=True)
    tipo_cita_info = TipoCitaSerializer(source='tipo_cita', read_only=True)
    cama_info = CamaSerializer(source='cama', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    
    class Meta:
        model = Cita
        fields = ['id', 'paciente', 'paciente_info', 'doctor', 'doctor_info', 
                  'tipo_cita', 'tipo_cita_info', 'cama', 'cama_info',
                  'fecha_hora', 'estado', 'estado_display', 'notas', 
                  'diagnostico', 'tratamiento', 'fecha_creacion', 'fecha_actualizacion']
        read_only_fields = ['fecha_creacion', 'fecha_actualizacion']
    
    def validate(self, data):
        """Validaciones personalizadas"""
        # Si se proporciona tipo_cita y no se proporciona doctor, asignar automáticamente
        if 'tipo_cita' in data and not data.get('doctor'):
            tipo_cita = data['tipo_cita']
            # Buscar un doctor disponible con la especialidad requerida
            doctor_disponible = Doctor.objects.filter(
                especialidad=tipo_cita.especialidad_requerida,
                disponible=True
            ).first()
            
            if doctor_disponible:
                data['doctor'] = doctor_disponible
            else:
                raise serializers.ValidationError(
                    f"No hay doctores disponibles con la especialidad {tipo_cita.especialidad_requerida}"
                )
        
        # Validar que el doctor tenga la especialidad requerida si se proporciona manualmente
        if data.get('doctor') and data.get('tipo_cita'):
            if data['doctor'].especialidad != data['tipo_cita'].especialidad_requerida:
                raise serializers.ValidationError(
                    f"El doctor seleccionado no tiene la especialidad requerida "
                    f"({data['tipo_cita'].especialidad_requerida})"
                )
        
        return data


class CitaCreateSerializer(serializers.ModelSerializer):
    """Serializer simplificado para crear citas (sin asignación automática de doctor)"""
    
    class Meta:
        model = Cita
        fields = ['id', 'paciente', 'doctor', 'tipo_cita', 'cama', 
                  'fecha_hora', 'estado', 'notas']
    
    def validate(self, data):
        """Validaciones personalizadas para creación"""
        # Si se proporciona tipo_cita y no se proporciona doctor, asignar automáticamente
        if 'tipo_cita' in data and not data.get('doctor'):
            tipo_cita = data['tipo_cita']
            # Buscar un doctor disponible con la especialidad requerida
            doctor_disponible = Doctor.objects.filter(
                especialidad=tipo_cita.especialidad_requerida,
                disponible=True
            ).first()
            
            if doctor_disponible:
                data['doctor'] = doctor_disponible
            else:
                raise serializers.ValidationError({
                    'doctor': f"No hay doctores disponibles con la especialidad {tipo_cita.especialidad_requerida}"
                })
        
        return data

