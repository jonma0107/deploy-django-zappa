# Guía de Despliegue en AWS con Zappa

Esta guía detalla paso a paso cómo desplegar la aplicación de clínica en AWS Lambda usando Zappa.

## Requisitos Previos

- Cuenta de AWS activa
- AWS CLI instalado y configurado
- Python 3.11 instalado localmente
- Git (opcional, para control de versiones)

## Paso 1: Configurar AWS CLI

Si aún no has configurado AWS CLI:

```bash
# Instalar AWS CLI (si no lo tienes)
pip install awscli

# Configurar credenciales
aws configure
```

Necesitarás:
- **AWS Access Key ID**: Tu clave de acceso
- **AWS Secret Access Key**: Tu clave secreta
- **Default region**: `us-east-1` (recomendado)
- **Default output format**: `json`

### Verificar configuración

```bash
aws sts get-caller-identity
```

Deberías ver tu información de usuario de AWS.

## Paso 2: Crear Base de Datos RDS PostgreSQL

### Opción A: Desde la Consola Web de AWS

1. Ve a **AWS Console** → **RDS** → **Create database**

2. Configuración:
   - **Engine**: PostgreSQL
   - **Version**: PostgreSQL 15.x o superior
   - **Templates**: Free tier (para pruebas) o Production
   - **DB instance identifier**: `database-1`
   - **Master username**: `postgresaws`
   - **Master password**: (usa un password fuerte, guárdalo)
   - **DB instance class**: db.t3.micro (Free tier) o superior
   - **Storage**: 20 GB (mínimo)
   - **VPC**: Default o crear uno nuevo
   - **Public access**: Yes (para desarrollo) / No (para producción con VPC)
   - **VPC security group**: Create new o seleccionar existente
   - **Initial database name**: `clinica_db`

3. Click **Create database**

4. Esperar 5-10 minutos hasta que el estado sea "Available"

5. Copiar el **Endpoint** (ejemplo: `clinica-db.xxxxxx.us-east-1.rds.amazonaws.com`)

### Opción B: Desde AWS CLI

```bash
aws rds create-db-instance \
    --db-instance-identifier clinica-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username postgres \
    --master-user-password TuPasswordSeguro123! \
    --allocated-storage 20 \
    --db-name clinica_db \
    --publicly-accessible \
    --backup-retention-period 7
```

Obtener el endpoint:

```bash
aws rds describe-db-instances \
    --db-instance-identifier database-1 \
    --query 'DBInstances[0].Endpoint.Address' \
    --output text
    --region us-east-2
```

## Paso 3: Configurar Security Group de RDS

Para permitir conexiones desde Lambda a RDS:

### Obtener el Security Group de RDS

**IMPORTANTE**: El identificador debe usar guiones (`-`), no guiones bajos (`_`). Por ejemplo, si tu instancia se llama `database-1`:

```bash
# Reemplaza 'database-1' con el nombre de tu instancia RDS
aws rds describe-db-instances \
  --db-instance-identifier database-1 \
  --query 'DBInstances[0].VpcSecurityGroups[0].VpcSecurityGroupId' \
  --output text \
  --region us-east-2
```

O para obtener toda la información de security groups:

```bash
aws rds describe-db-instances \
    --db-instance-identifier database-1 \
    --query 'DBInstances[0].VpcSecurityGroups' \
    --output json \
    --region us-east-2
```

### Permitir acceso desde cualquier IP (solo desarrollo)

Una vez que obtengas el ID real del security group (ej: `sg-0123456789abcdef`), ejecuta:

```bash
# Reemplaza 'sg-XXXXX' con el ID real de tu security group
aws ec2 authorize-security-group-ingress \
    --group-id sg-0123456789abcdef \
    --protocol tcp \
    --port 5432 \
    --cidr 0.0.0.0/0
```

**⚠️ IMPORTANTE**: Para producción, restringe el acceso solo al security group de Lambda.

## Paso 4: Crear Bucket S3 para Zappa

Zappa necesita un bucket S3 para almacenar el código empaquetado:

```bash
aws s3 mb s3://zappa-clinica-deployments --region us-east-2
```

Verificar que se creó:

```bash
aws s3 ls | grep zappa-clinica
```

**⚠️ IMPORTANTE**: Que la región de la Lambda sea la misma de la base de datos RDS.

## Paso 5: Configurar Variables de Entorno

Edita el archivo `zappa_settings.json` y actualiza las variables de entorno:

```json
{
    "production": {
        "environment_variables": {
            "USE_RDS": "True",
            "DEBUG": "False",
            "SECRET_KEY": "genera-una-clave-secreta-muy-larga-y-aleatoria-aqui",
            "ALLOWED_HOSTS": "*.execute-api.us-east-1.amazonaws.com",
            "DB_NAME": "clinica_db",
            "DB_USER": "postgres",
            "DB_PASSWORD": "TuPasswordRDS",
            "DB_HOST": "clinica-db.xxxxxx.us-east-1.rds.amazonaws.com",
            "DB_PORT": "5432"
        }
    }
}
```

### Generar SECRET_KEY seguro

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## Paso 6: Desplegar con Zappa

### Activar entorno virtual

```bash
cd /home/ticsocial/Escritorio/Developer/Autodidacta/django-aws
source venv/bin/activate
```

### Primer despliegue

```bash
zappa deploy production
```

Este proceso CREARÁ AUTOMÁTICAMENTE:
- Empaqueta tu aplicación Django
- Crea un archivo .zip con todas las dependencias
- Sube el .zip a S3
- Crea una función Lambda
- Configura API Gateway
- Retorna la URL de tu API

**Salida esperada:**
```
Deploying...
Packaging project...
Uploading zappa-clinica-deployments/production-template.json...
Waiting for stack to complete...
Deploying API Gateway...
Deployment complete!: https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/production
```

### Actualizaciones posteriores

Después del primer despliegue, usa:

```bash
zappa update production
```

## Paso 7: Ejecutar Migraciones en Lambda

```bash
zappa manage production "migrate"
```

Salida esperada:
```
Running migrations...
Operations to perform:
  Apply all migrations: admin, auth, clinica, contenttypes, sessions
Running migrations:
  Applying clinica.0001_initial... OK
  ...
```

## Paso 8: Crear Superusuario

```bash
zappa manage production "createsuperuser"
```

Sigue las instrucciones para crear el superusuario.

## Paso 9: Cargar Datos Iniciales

```bash
zappa manage production "init_data"
```

Esto creará datos de prueba (doctores, pacientes, citas, etc.).

## Paso 10: Probar la API

Tu API estará disponible en la URL proporcionada por Zappa:

```
https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/production/api/
```

### Endpoints principales:

- `GET /production/api/tipos-cita/` - Listar tipos de cita
- `GET /production/api/doctores/` - Listar doctores
- `GET /production/api/pacientes/` - Listar pacientes
- `GET /production/api/camas/` - Listar camas
- `GET /production/api/citas/` - Listar citas

### Probar con curl:

```bash
curl https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/production/api/doctores/
```

### Probar con navegador:

Visita:
```
https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/production/api/
```

## Comandos Útiles de Zappa

### Ver logs en tiempo real

```bash
zappa tail production
```

### Ver logs de las últimas horas

```bash
zappa tail production --since 2h
```

### Ver estado del despliegue

```bash
zappa status production
```

### Ejecutar shell de Django en Lambda

```bash
zappa manage production "shell"
```

### Ejecutar comando personalizado

```bash
zappa manage production "tu_comando"
```

### Deshacer el despliegue (eliminar todo)

```bash
zappa undeploy production
```

**⚠️ CUIDADO**: Esto eliminará la función Lambda y API Gateway, pero NO la base de datos RDS.

## Configuración de Dominio Personalizado (Opcional)

### Requisitos:
- Dominio registrado (Route 53, GoDaddy, etc.)
- Certificado SSL (AWS Certificate Manager)

### Pasos:

1. **Crear certificado SSL en ACM**:
   - Ve a AWS Certificate Manager
   - Request certificate
   - Domain: `api.tudominio.com`
   - Verificar dominio

2. **Configurar en Zappa**:

Edita `zappa_settings.json`:

```json
{
    "production": {
        ...
        "domain": "api.tudominio.com",
        "certificate_arn": "arn:aws:acm:us-east-1:xxxxx:certificate/xxxxx"
    }
}
```

3. **Desplegar con dominio**:

```bash
zappa certify production
```

4. **Configurar DNS**:

Agregar registro CNAME en tu DNS:
```
api.tudominio.com -> xxxxxxxxxx.execute-api.us-east-1.amazonaws.com
```

## Monitoreo y Logs

### CloudWatch Logs

Los logs de Lambda se guardan automáticamente en CloudWatch:

1. Ve a **AWS Console** → **CloudWatch** → **Log groups**
2. Busca `/aws/lambda/clinica-project-production`
3. Explora los logs

### Métricas

Ve a **AWS Console** → **Lambda** → Tu función → **Monitoring**

Métricas disponibles:
- Invocaciones
- Duración
- Errores
- Throttles

## Troubleshooting

### Error: "Unable to import module 'handler'"

Solución:
```bash
zappa update production
```

### Error: "No module named 'psycopg2'"

Verifica que `requirements.txt` tenga:
```
psycopg2-binary==2.9.11
```

### Error: "FATAL: password authentication failed"

Verifica:
- Password de RDS correcto en `zappa_settings.json`
- Usuario correcto (`postgres`)
- Base de datos existe (`clinica_db`)

### Error: "could not connect to server"

Verifica:
- Security group de RDS permite conexiones
- Endpoint de RDS correcto
- Puerto correcto (5432)

### Error: "Package too large"

Soluciones:
1. En `zappa_settings.json`, agregar:
   ```json
   "slim_handler": true
   ```

2. Excluir más archivos:
   ```json
   "exclude": ["*.git*", "*.md", "tests/*", "docs/*"]
   ```

3. Usar Lambda Layers para dependencias grandes

### Timeout en Lambda

Aumentar timeout en `zappa_settings.json`:
```json
"timeout_seconds": 300
```

### Out of Memory

Aumentar memoria en `zappa_settings.json`:
```json
"memory_size": 1024
```

## Costos Estimados

Para una aplicación pequeña/mediana:

| Servicio | Costo Mensual Estimado |
|----------|------------------------|
| Lambda | ~$0-5 (dentro del free tier: 1M requests) |
| API Gateway | ~$0-3.50 (dentro del free tier: 1M calls) |
| RDS db.t3.micro | ~$15-20 |
| S3 | ~$0.50 |
| CloudWatch | ~$1 |
| **TOTAL** | **~$17-30/mes** |

**Free Tier de AWS** (primer año):
- Lambda: 1M requests gratis/mes
- API Gateway: 1M calls gratis/mes
- RDS: 750 horas/mes de db.t3.micro (solo primer año)

## Backup y Seguridad

### Backup de RDS

Habilitar backups automáticos:
```bash
aws rds modify-db-instance \
    --db-instance-identifier clinica-db \
    --backup-retention-period 7 \
    --apply-immediately
```

### Crear snapshot manual:

```bash
aws rds create-db-snapshot \
    --db-snapshot-identifier clinica-snapshot-$(date +%Y%m%d) \
    --db-instance-identifier clinica-db
```

### Variables de entorno seguras

Para producción, usa **AWS Systems Manager Parameter Store**:

```bash
# Guardar password
aws ssm put-parameter \
    --name "/clinica/prod/db_password" \
    --value "TuPasswordSeguro" \
    --type "SecureString"

# Leer en código Python
import boto3
ssm = boto3.client('ssm', region_name='us-east-1')
password = ssm.get_parameter(Name='/clinica/prod/db_password', WithDecryption=True)['Parameter']['Value']
```

## Eliminación Completa (Cleanup)

Para eliminar todos los recursos:

```bash
# 1. Deshacer despliegue de Zappa
zappa undeploy production

# 2. Eliminar RDS (con snapshot final)
aws rds delete-db-instance \
    --db-instance-identifier clinica-db \
    --final-db-snapshot-identifier clinica-final-snapshot

# 3. Eliminar bucket S3
aws s3 rb s3://zappa-clinica-deployments --force

# 4. Eliminar CloudWatch Logs (opcional)
aws logs delete-log-group --log-group-name /aws/lambda/clinica-project-production
```

## Soporte y Recursos

- [Documentación de Zappa](https://github.com/Miserlou/Zappa)
- [Django on AWS Lambda](https://docs.aws.amazon.com/lambda/latest/dg/python-handler.html)
- [AWS RDS Documentation](https://docs.aws.amazon.com/rds/)
- [AWS Free Tier](https://aws.amazon.com/free/)

## ¡Listo!

Tu aplicación de clínica ahora está desplegada en AWS Lambda y lista para usar. 🎉

URL de tu API:
```
https://xxxxxxxxxx.execute-api.us-east-1.amazonaws.com/production/api/
```

