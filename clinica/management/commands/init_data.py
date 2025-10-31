from django.core.management.base import BaseCommand
from clinica.models import TipoCita, Doctor, Paciente, Cama, Cita
from django.utils import timezone
from datetime import timedelta


class Command(BaseCommand):
    help = 'Inicializa la base de datos con datos de prueba para la clínica'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS('Iniciando creación de datos de prueba...'))

        # Crear Tipos de Cita
        self.stdout.write('Creando tipos de cita...')
        tipos_cita = [
            {
                'nombre': 'Consulta General',
                'especialidad_requerida': 'Medicina General',
                'duracion_minutos': 30,
                'descripcion': 'Consulta médica general'
            },
            {
                'nombre': 'Consulta Cardiológica',
                'especialidad_requerida': 'Cardiología',
                'duracion_minutos': 45,
                'descripcion': 'Evaluación cardiovascular'
            },
            {
                'nombre': 'Consulta Pediátrica',
                'especialidad_requerida': 'Pediatría',
                'duracion_minutos': 30,
                'descripcion': 'Atención médica para niños'
            },
            {
                'nombre': 'Cirugía General',
                'especialidad_requerida': 'Cirugía',
                'duracion_minutos': 120,
                'descripcion': 'Procedimientos quirúrgicos generales'
            },
            {
                'nombre': 'Consulta Neurológica',
                'especialidad_requerida': 'Neurología',
                'duracion_minutos': 45,
                'descripcion': 'Evaluación del sistema nervioso'
            },
        ]

        for tipo_data in tipos_cita:
            tipo, created = TipoCita.objects.get_or_create(
                nombre=tipo_data['nombre'],
                defaults=tipo_data
            )
            if created:
                self.stdout.write(f'  ✓ Creado: {tipo.nombre}')

        # Crear Doctores
        self.stdout.write('Creando doctores...')
        doctores = [
            {
                'nombre': 'Carlos',
                'apellido': 'Rodríguez',
                'especialidad': 'Medicina General',
                'telefono': '+51 999 111 222',
                'email': 'carlos.rodriguez@clinica.com',
                'disponible': True
            },
            {
                'nombre': 'María',
                'apellido': 'González',
                'especialidad': 'Cardiología',
                'telefono': '+51 999 222 333',
                'email': 'maria.gonzalez@clinica.com',
                'disponible': True
            },
            {
                'nombre': 'José',
                'apellido': 'Martínez',
                'especialidad': 'Pediatría',
                'telefono': '+51 999 333 444',
                'email': 'jose.martinez@clinica.com',
                'disponible': True
            },
            {
                'nombre': 'Ana',
                'apellido': 'López',
                'especialidad': 'Cirugía',
                'telefono': '+51 999 444 555',
                'email': 'ana.lopez@clinica.com',
                'disponible': True
            },
            {
                'nombre': 'Pedro',
                'apellido': 'Sánchez',
                'especialidad': 'Neurología',
                'telefono': '+51 999 555 666',
                'email': 'pedro.sanchez@clinica.com',
                'disponible': True
            },
            {
                'nombre': 'Laura',
                'apellido': 'Fernández',
                'especialidad': 'Medicina General',
                'telefono': '+51 999 666 777',
                'email': 'laura.fernandez@clinica.com',
                'disponible': False  # No disponible
            },
        ]

        for doctor_data in doctores:
            doctor, created = Doctor.objects.get_or_create(
                email=doctor_data['email'],
                defaults=doctor_data
            )
            if created:
                self.stdout.write(f'  ✓ Creado: Dr. {doctor.nombre} {doctor.apellido} - {doctor.especialidad}')

        # Crear Pacientes
        self.stdout.write('Creando pacientes...')
        pacientes = [
            {
                'nombre': 'Juan',
                'apellido': 'Pérez',
                'dni': '12345678',
                'telefono': '+51 987 654 321',
                'email': 'juan.perez@email.com',
                'fecha_nacimiento': '1985-05-15',
                'direccion': 'Av. Principal 123, Lima'
            },
            {
                'nombre': 'Sofía',
                'apellido': 'Torres',
                'dni': '23456789',
                'telefono': '+51 987 654 322',
                'email': 'sofia.torres@email.com',
                'fecha_nacimiento': '1990-08-20',
                'direccion': 'Jr. Los Olivos 456, Lima'
            },
            {
                'nombre': 'Miguel',
                'apellido': 'Ramírez',
                'dni': '34567890',
                'telefono': '+51 987 654 323',
                'email': 'miguel.ramirez@email.com',
                'fecha_nacimiento': '1978-12-10',
                'direccion': 'Calle Las Flores 789, Lima'
            },
            {
                'nombre': 'Carmen',
                'apellido': 'Vargas',
                'dni': '45678901',
                'telefono': '+51 987 654 324',
                'email': 'carmen.vargas@email.com',
                'fecha_nacimiento': '1995-03-25',
                'direccion': 'Av. Los Pinos 321, Lima'
            },
            {
                'nombre': 'Roberto',
                'apellido': 'Castro',
                'dni': '56789012',
                'telefono': '+51 987 654 325',
                'email': 'roberto.castro@email.com',
                'fecha_nacimiento': '1982-07-08',
                'direccion': 'Jr. San Martín 654, Lima'
            },
        ]

        for paciente_data in pacientes:
            paciente, created = Paciente.objects.get_or_create(
                dni=paciente_data['dni'],
                defaults=paciente_data
            )
            if created:
                self.stdout.write(f'  ✓ Creado: {paciente.nombre} {paciente.apellido} - DNI: {paciente.dni}')

        # Crear Camas
        self.stdout.write('Creando camas...')
        camas = []
        
        # Camas UCI
        for i in range(1, 6):
            camas.append({
                'numero': f'UCI-{i:02d}',
                'tipo': 'UCI',
                'piso': 3,
                'sala': 'UCI Principal',
                'ocupada': i <= 2  # Primeras 2 ocupadas
            })
        
        # Camas Generales
        for i in range(1, 11):
            camas.append({
                'numero': f'GEN-{i:02d}',
                'tipo': 'GENERAL',
                'piso': 2,
                'sala': f'Sala {(i-1)//5 + 1}',
                'ocupada': i <= 3  # Primeras 3 ocupadas
            })
        
        # Camas de Emergencia
        for i in range(1, 4):
            camas.append({
                'numero': f'EMG-{i:02d}',
                'tipo': 'EMERGENCIA',
                'piso': 1,
                'sala': 'Emergencia',
                'ocupada': False
            })
        
        # Camas de Pediatría
        for i in range(1, 6):
            camas.append({
                'numero': f'PED-{i:02d}',
                'tipo': 'PEDIATRIA',
                'piso': 2,
                'sala': 'Pediatría',
                'ocupada': i <= 1  # Primera ocupada
            })

        for cama_data in camas:
            cama, created = Cama.objects.get_or_create(
                numero=cama_data['numero'],
                defaults=cama_data
            )
            if created:
                estado = "Ocupada" if cama.ocupada else "Disponible"
                self.stdout.write(f'  ✓ Creada: {cama.numero} - {cama.get_tipo_display()} - {estado}')

        # Crear Citas de Ejemplo
        self.stdout.write('Creando citas de ejemplo...')
        
        # Obtener objetos necesarios
        tipo_general = TipoCita.objects.filter(nombre='Consulta General').first()
        tipo_cardio = TipoCita.objects.filter(nombre='Consulta Cardiológica').first()
        tipo_pediatrica = TipoCita.objects.filter(nombre='Consulta Pediátrica').first()
        
        doctor_general = Doctor.objects.filter(especialidad='Medicina General', disponible=True).first()
        doctor_cardio = Doctor.objects.filter(especialidad='Cardiología').first()
        doctor_pediatra = Doctor.objects.filter(especialidad='Pediatría').first()
        
        paciente1 = Paciente.objects.filter(dni='12345678').first()
        paciente2 = Paciente.objects.filter(dni='23456789').first()
        paciente3 = Paciente.objects.filter(dni='34567890').first()
        
        cama_disponible = Cama.objects.filter(ocupada=False).first()

        # Crear algunas citas
        if tipo_general and doctor_general and paciente1:
            cita, created = Cita.objects.get_or_create(
                paciente=paciente1,
                tipo_cita=tipo_general,
                fecha_hora=timezone.now() + timedelta(days=1, hours=10),
                defaults={
                    'doctor': doctor_general,
                    'estado': 'PROGRAMADA',
                    'notas': 'Primera consulta del paciente'
                }
            )
            if created:
                self.stdout.write(f'  ✓ Creada cita para {paciente1.nombre} {paciente1.apellido}')

        if tipo_cardio and doctor_cardio and paciente2:
            cita, created = Cita.objects.get_or_create(
                paciente=paciente2,
                tipo_cita=tipo_cardio,
                fecha_hora=timezone.now() + timedelta(days=2, hours=14),
                defaults={
                    'doctor': doctor_cardio,
                    'estado': 'CONFIRMADA',
                    'notas': 'Control cardiológico mensual'
                }
            )
            if created:
                self.stdout.write(f'  ✓ Creada cita para {paciente2.nombre} {paciente2.apellido}')

        if tipo_pediatrica and doctor_pediatra and paciente3 and cama_disponible:
            cita, created = Cita.objects.get_or_create(
                paciente=paciente3,
                tipo_cita=tipo_pediatrica,
                fecha_hora=timezone.now() + timedelta(days=3, hours=9),
                defaults={
                    'doctor': doctor_pediatra,
                    'cama': cama_disponible,
                    'estado': 'PROGRAMADA',
                    'notas': 'Consulta pediátrica con internación'
                }
            )
            if created:
                cama_disponible.ocupada = True
                cama_disponible.save()
                self.stdout.write(f'  ✓ Creada cita para {paciente3.nombre} {paciente3.apellido} con cama asignada')

        self.stdout.write(self.style.SUCCESS('\n✅ Datos de prueba creados exitosamente!'))
        self.stdout.write(self.style.SUCCESS('\nResumen:'))
        self.stdout.write(f'  • Tipos de Cita: {TipoCita.objects.count()}')
        self.stdout.write(f'  • Doctores: {Doctor.objects.count()}')
        self.stdout.write(f'  • Pacientes: {Paciente.objects.count()}')
        self.stdout.write(f'  • Camas: {Cama.objects.count()}')
        self.stdout.write(f'  • Citas: {Cita.objects.count()}')

