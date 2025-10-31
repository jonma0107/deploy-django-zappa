from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TipoCitaViewSet, DoctorViewSet, PacienteViewSet, CamaViewSet, CitaViewSet

# Crear el router y registrar los viewsets
router = DefaultRouter()
router.register(r'tipos-cita', TipoCitaViewSet, basename='tipocita')
router.register(r'doctores', DoctorViewSet, basename='doctor')
router.register(r'pacientes', PacienteViewSet, basename='paciente')
router.register(r'camas', CamaViewSet, basename='cama')
router.register(r'citas', CitaViewSet, basename='cita')

urlpatterns = [
    path('', include(router.urls)),
]

