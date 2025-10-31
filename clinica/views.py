from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from .models import TipoCita, Doctor, Paciente, Cama, Cita
from .serializers import (
    TipoCitaSerializer, DoctorSerializer, PacienteSerializer, 
    CamaSerializer, CitaSerializer, CitaCreateSerializer
)


class TipoCitaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar tipos de citas
    """
    queryset = TipoCita.objects.all()
    serializer_class = TipoCitaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'especialidad_requerida']
    ordering_fields = ['nombre', 'especialidad_requerida']


class DoctorViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar doctores
    """
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'apellido', 'especialidad']
    ordering_fields = ['apellido', 'nombre', 'especialidad']
    
    @action(detail=False, methods=['get'])
    def disponibles(self, request):
        """Obtener solo doctores disponibles"""
        doctores = self.queryset.filter(disponible=True)
        
        # Filtrar por especialidad si se proporciona
        especialidad = request.query_params.get('especialidad', None)
        if especialidad:
            doctores = doctores.filter(especialidad=especialidad)
        
        serializer = self.get_serializer(doctores, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cambiar_disponibilidad(self, request, pk=None):
        """Cambiar la disponibilidad de un doctor"""
        doctor = self.get_object()
        doctor.disponible = not doctor.disponible
        doctor.save()
        serializer = self.get_serializer(doctor)
        return Response(serializer.data)


class PacienteViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar pacientes
    """
    queryset = Paciente.objects.all()
    serializer_class = PacienteSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['nombre', 'apellido', 'dni', 'email']
    ordering_fields = ['apellido', 'nombre', 'fecha_registro']
    
    @action(detail=True, methods=['get'])
    def historial_citas(self, request, pk=None):
        """Obtener historial de citas de un paciente"""
        paciente = self.get_object()
        citas = paciente.citas.all()
        serializer = CitaSerializer(citas, many=True)
        return Response(serializer.data)


class CamaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar camas
    """
    queryset = Cama.objects.all()
    serializer_class = CamaSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['numero', 'tipo', 'sala']
    ordering_fields = ['numero', 'tipo', 'piso']
    
    @action(detail=False, methods=['get'])
    def disponibles(self, request):
        """Obtener solo camas disponibles"""
        camas = self.queryset.filter(ocupada=False)
        
        # Filtrar por tipo si se proporciona
        tipo = request.query_params.get('tipo', None)
        if tipo:
            camas = camas.filter(tipo=tipo)
        
        serializer = self.get_serializer(camas, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cambiar_ocupacion(self, request, pk=None):
        """Cambiar el estado de ocupación de una cama"""
        cama = self.get_object()
        cama.ocupada = not cama.ocupada
        cama.save()
        serializer = self.get_serializer(cama)
        return Response(serializer.data)


class CitaViewSet(viewsets.ModelViewSet):
    """
    ViewSet para gestionar citas
    """
    queryset = Cita.objects.all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['paciente__nombre', 'paciente__apellido', 'doctor__nombre', 
                     'doctor__apellido', 'estado']
    ordering_fields = ['fecha_hora', 'estado', 'fecha_creacion']
    
    def get_serializer_class(self):
        """Usar serializer diferente para crear/actualizar vs listar"""
        if self.action in ['create', 'update', 'partial_update']:
            return CitaCreateSerializer
        return CitaSerializer
    
    def perform_create(self, serializer):
        """Crear una cita con asignación automática de doctor si es necesario"""
        cita = serializer.save()
        
        # Si se asignó una cama, marcarla como ocupada
        if cita.cama:
            cita.cama.ocupada = True
            cita.cama.save()
    
    def perform_update(self, serializer):
        """Actualizar una cita y manejar cambios en cama"""
        cita_anterior = self.get_object()
        cama_anterior = cita_anterior.cama
        
        cita = serializer.save()
        
        # Si cambió la cama, liberar la anterior y ocupar la nueva
        if cama_anterior != cita.cama:
            if cama_anterior:
                cama_anterior.ocupada = False
                cama_anterior.save()
            if cita.cama:
                cita.cama.ocupada = True
                cita.cama.save()
    
    @action(detail=False, methods=['get'])
    def por_estado(self, request):
        """Filtrar citas por estado"""
        estado = request.query_params.get('estado', None)
        if estado:
            citas = self.queryset.filter(estado=estado)
        else:
            return Response(
                {"error": "Debe proporcionar el parámetro 'estado'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(citas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_doctor(self, request):
        """Filtrar citas por doctor"""
        doctor_id = request.query_params.get('doctor_id', None)
        if doctor_id:
            citas = self.queryset.filter(doctor_id=doctor_id)
        else:
            return Response(
                {"error": "Debe proporcionar el parámetro 'doctor_id'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = self.get_serializer(citas, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def por_fecha(self, request):
        """Filtrar citas por rango de fechas"""
        fecha_inicio = request.query_params.get('fecha_inicio', None)
        fecha_fin = request.query_params.get('fecha_fin', None)
        
        if not fecha_inicio or not fecha_fin:
            return Response(
                {"error": "Debe proporcionar 'fecha_inicio' y 'fecha_fin'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        citas = self.queryset.filter(
            fecha_hora__range=[fecha_inicio, fecha_fin]
        )
        
        serializer = self.get_serializer(citas, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def cambiar_estado(self, request, pk=None):
        """Cambiar el estado de una cita"""
        cita = self.get_object()
        nuevo_estado = request.data.get('estado', None)
        
        if not nuevo_estado:
            return Response(
                {"error": "Debe proporcionar el nuevo 'estado'"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar que el estado sea válido
        estados_validos = [choice[0] for choice in Cita.ESTADO_CHOICES]
        if nuevo_estado not in estados_validos:
            return Response(
                {"error": f"Estado no válido. Estados válidos: {estados_validos}"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        cita.estado = nuevo_estado
        cita.save()
        
        # Si la cita se completa o cancela, liberar la cama
        if nuevo_estado in ['COMPLETADA', 'CANCELADA', 'NO_ASISTIO'] and cita.cama:
            cita.cama.ocupada = False
            cita.cama.save()
        
        serializer = self.get_serializer(cita)
        return Response(serializer.data)
