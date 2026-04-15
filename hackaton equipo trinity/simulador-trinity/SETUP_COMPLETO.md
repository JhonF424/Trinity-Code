# 🎯 RESUMEN DE CONFIGURACIÓN - Base de Datos MySQL + FastAPI

## ✅ Archivos Creados

### Configuración Docker
- ✅ `docker-compose.yml` - Orquestación de MySQL y Backend
- ✅ `init.sql` - Script de inicialización de base de datos con tablas y datos
- ✅ `.env` y `.env.example` - Variables de entorno

### Código Backend
- ✅ `app/database.py` - Configuración de SQLAlchemy con conexión asíncrona
- ✅ `app/models/db_models.py` - Modelo de Usuario
- ✅ `app/models/db_perfil_inversion.py` - Modelo de Perfiles de Inversión
- ✅ `app/models/db_simulacion.py` - Modelos de Simulación y Proyección
- ✅ `app/models/db_alerta.py` - Modelo de Alertas
- ✅ `app/main.py` - Actualizado con conexión a BD y health check

### Utilidades y Ejemplos
- ✅ `app/create_tables.py` - Script para crear tablas con SQLAlchemy
- ✅ `app/routers/perfiles_ejemplo.py` - Ejemplo de router con BD
- ✅ `app/GUIA_BASE_DATOS.py` - Guía completa de operaciones CRUD
- ✅ `test_db_connection.py` - Script de prueba de conexión
- ✅ `start.sh` - Script automatizado de inicio
- ✅ `DATABASE_README.md` - Documentación completa

### Dependencias Agregadas
```
sqlalchemy          # ORM
aiomysql           # Driver MySQL asíncrono
pymysql            # Driver MySQL alternativo
cryptography       # Para funciones de seguridad
python-dotenv      # Variables de entorno
passlib[bcrypt]    # Hash de contraseñas
python-multipart   # Para form data
```

## 🚀 Inicio Rápido

### Opción 1: Usar el script automatizado (Recomendado)
```bash
cd simulador-trinity
./start.sh
```

### Opción 2: Manual
```bash
cd simulador-trinity

# 1. Iniciar servicios
docker-compose up -d

# 2. Ver logs
docker-compose logs -f

# 3. Probar conexión
python test_db_connection.py
```

## 📊 Estructura de Base de Datos

### Tablas Creadas Automáticamente

1. **usuarios** - Usuarios del sistema
   - email, nombre, hashed_password, is_active
   - Relaciones: simulaciones, alertas

2. **perfiles_inversion** - Perfiles de riesgo
   - Conservador (4.5% rentabilidad)
   - Moderado (6.5% rentabilidad)
   - Agresivo (9% rentabilidad)

3. **simulaciones** - Histórico de simulaciones
   - usuario_id, perfil_id, edad, horizonte
   - capital_proyectado, total_aportado

4. **proyecciones_anuales** - Detalle anual
   - simulacion_id, anio, edad
   - aporte_anual, saldo_estimado

5. **alertas** - Notificaciones
   - usuario_id, tipo, mensaje, severidad

## 🔗 Endpoints Disponibles

```bash
# Health checks
GET  http://localhost:8000/health
GET  http://localhost:8000/health/db

# Documentación
GET  http://localhost:8000/docs        # Swagger UI
GET  http://localhost:8000/redoc       # ReDoc

# Autenticación (tus routers existentes)
POST /api/v1/auth/register
POST /api/v1/auth/login

# Simulación (tus routers existentes)
POST /api/v1/simulation/run

# Notificaciones por correo
POST /api/v1/simulation/notify
```

## Configuracion de Mailtrap para sandbox

Si no tienes dominio propio, deja Mailtrap en sandbox. Esa es ahora la configuracion por defecto del proyecto y redirige todos los correos al inbox de pruebas de Mailtrap.

Configura estas variables en tu archivo `.env`:

```bash
MAILTRAP_API_TOKEN=tu_token_de_mailtrap
# o MAILTRAP_API_KEY=tu_token_de_mailtrap
MAILTRAP_USE_SANDBOX=true
MAILTRAP_INBOX_ID=tu_inbox_id_de_mailtrap
MAILTRAP_SENDER_EMAIL=sandbox@example.com
MAILTRAP_SENDER_NAME=Simulador Trinity
```

Con esta configuracion el correo no se entrega al `recipient_email` real del payload; Mailtrap lo captura dentro del inbox sandbox.

## Configuracion de Mailtrap para entrega real

El backend ya soporta Mailtrap tanto en sandbox como en entrega real. Si quieres que el correo llegue al destinatario indicado y no al inbox de pruebas, configura estas variables en tu archivo `.env`:

```bash
MAILTRAP_API_TOKEN=tu_token_de_email_sending
# o MAILTRAP_API_KEY=tu_token_de_email_sending
MAILTRAP_USE_SANDBOX=false
MAILTRAP_SENDER_EMAIL=no-reply@tu-dominio-verificado.com
MAILTRAP_SENDER_NAME=Simulador Trinity
```

`MAILTRAP_INBOX_ID` solo es obligatorio si activas sandbox.

### Que debes ajustar en tu cuenta de Mailtrap

1. Entra a Email Sending, no al producto Email Sandbox.
2. Crea o usa un API token de Email Sending.
3. Agrega y verifica un dominio de envio.
4. Configura los registros DNS que Mailtrap te entregue para ese dominio.
5. Espera a que el dominio quede en estado verificado.
6. Usa como `MAILTRAP_SENDER_EMAIL` una direccion perteneciente a ese dominio verificado.

Si no completas esos pasos, Mailtrap no entregara correos reales aunque el endpoint responda correctamente a nivel de codigo.

Despues de cambiar el archivo `.env`, reinicia el backend para asegurar que tome la configuracion nueva.

### Prueba del endpoint

Ejemplo de payload para `POST /api/v1/simulation/notify`:

```json
{
   "recipient_email": "destinatario@correo.com",
   "recipient_name": "Cliente Demo",
   "subject": "Resumen de simulacion",
   "message": "Adjunto el resumen de tu escenario proyectado.",
   "simulation": {
      "perfil": "moderado",
      "descripcion_perfil": "Perfil balanceado entre riesgo y retorno.",
      "edad_actual": 30,
      "edad_retiro": 60,
      "horizonte_anios": 30,
      "aporte_mensual": 500000,
      "incremento_anual_aporte_pct": 0,
      "rentabilidad_estimada_anual_pct": 6.5,
      "riesgo_estimado_anual_pct": 8.2,
      "capital_proyectado": 650000000,
      "total_aportado": 180000000,
      "rendimiento_estimado": 470000000,
      "proyeccion_anual": [
         {
            "anio": 1,
            "edad": 31,
            "aporte_anual": 6000000,
            "saldo_estimado": 6390000
         }
      ]
   }
}
```

Con `MAILTRAP_USE_SANDBOX=false`, el correo se enviara al `recipient_email` del payload. Con `MAILTRAP_USE_SANDBOX=true`, el correo se redirige al inbox sandbox configurado.

Si Mailtrap rechaza el envio por token, dominio o permisos, el endpoint ahora devolvera el detalle del proveedor para que puedas corregir la configuracion sin depender de logs internos.

## 💡 Cómo Usar la BD en tus Routers

### 1. Importar dependencias
```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.db_models import UsuarioDB
```

### 2. Usar en endpoints
```python
@router.get("/usuarios/{id}")
async def obtener_usuario(
    id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(
        select(UsuarioDB).where(UsuarioDB.id == id)
    )
    usuario = result.scalar_one_or_none()
    return usuario
```

### 3. Crear registros
```python
@router.post("/usuarios")
async def crear_usuario(
    email: str,
    nombre: str,
    db: AsyncSession = Depends(get_db)
):
    nuevo = UsuarioDB(email=email, nombre=nombre)
    db.add(nuevo)
    await db.flush()
    return nuevo
```

## 🔍 Verificación

### 1. Verificar servicios corriendo
```bash
docker-compose ps
```

### 2. Probar conexión
```bash
python test_db_connection.py
```

### 3. Ver logs
```bash
docker-compose logs -f backend
docker-compose logs -f mysql
```

### 4. Conectar a MySQL manualmente
```bash
docker exec -it trinity-mysql mysql -u trinity_user -p simulador_trinity
# Contraseña: trinity_pass_2026
```

## 📝 Próximos Pasos

1. **Instalar dependencias localmente** (para desarrollo sin Docker):
   ```bash
   pip install -r requirements.txt
   ```

2. **Revisar los ejemplos**:
   - `app/GUIA_BASE_DATOS.py` - Guía completa de CRUD
   - `app/routers/perfiles_ejemplo.py` - Router de ejemplo

3. **Actualizar tus routers existentes**:
   - `app/routers/auth.py` - Agregar operaciones de BD
   - `app/routers/simulation.py` - Guardar simulaciones en BD

4. **Configurar Alembic** (opcional, para migraciones):
   ```bash
   pip install alembic
   alembic init alembic
   ```

## ⚠️ IMPORTANTE para Producción

1. **Cambiar credenciales** en `.env`:
   - SECRET_KEY diferente
   - Contraseñas de MySQL seguras

2. **Configurar CORS** en `app/main.py`:
   - Especificar dominios permitidos en lugar de "*"

3. **Usar HTTPS**:
   - Configurar certificados SSL

4. **Backups de base de datos**:
   - Configurar backups automáticos del volumen

## 🆘 Soporte

Si tienes problemas:
1. Revisa `DATABASE_README.md` para solución de problemas
2. Verifica logs: `docker-compose logs`
3. Prueba la conexión: `python test_db_connection.py`

## 📚 Documentación de Referencia

- Ver `app/GUIA_BASE_DATOS.py` para ejemplos de CRUD
- Ver `app/routers/perfiles_ejemplo.py` para router completo
- Ver `DATABASE_README.md` para guía detallada
