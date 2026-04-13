# Configuración de Base de Datos y Servicios para Simulador Trinity

## 📋 Requisitos Previos

- Docker y Docker Compose instalados
- Python 3.12 o superior
- Git

## 🚀 Configuración Inicial

### 1. Configurar Variables de Entorno

Copia el archivo de ejemplo y ajusta las variables según tu entorno:

```bash
cp .env.example .env
```

### 2. Iniciar los Servicios con Docker Compose

El archivo `docker-compose.yml` incluye:
- **MySQL 8.0**: Base de datos
- **Backend FastAPI**: API REST

```bash
# Iniciar todos los servicios
docker-compose up -d

# Ver los logs
docker-compose logs -f

# Detener los servicios
docker-compose down

# Detener y eliminar los volúmenes (⚠️ elimina los datos)
docker-compose down -v
```

### 3. Desarrollo Local (sin Docker)

Si prefieres ejecutar el backend localmente:

#### Instalar Dependencias

```bash
cd simulador-trinity
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Iniciar solo MySQL con Docker

```bash
docker-compose up mysql -d
```

#### Ejecutar el Backend

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🗄️ Base de Datos

### Estructura de Tablas

El script `init.sql` crea automáticamente:

1. **usuarios**: Información de usuarios registrados
2. **perfiles_inversion**: Perfiles de riesgo (Conservador, Moderado, Agresivo)
3. **simulaciones**: Registro de simulaciones realizadas
4. **proyecciones_anuales**: Detalles anuales de cada simulación
5. **alertas**: Notificaciones para usuarios

### Credenciales por Defecto

- **Host**: localhost
- **Puerto**: 3306
- **Base de datos**: simulador_trinity
- **Usuario**: trinity_user
- **Contraseña**: trinity_pass_2026
- **Root password**: trinity_root_2026

⚠️ **IMPORTANTE**: Cambiar estas credenciales en producción.

### Usuario de Prueba

- **Email**: test@trinity.com
- **Contraseña**: test123

### Conexión Manual a MySQL

```bash
# Desde el contenedor
docker exec -it trinity-mysql mysql -u trinity_user -p simulador_trinity

# O usando un cliente local
mysql -h 127.0.0.1 -P 3306 -u trinity_user -p simulador_trinity
```

### Crear Tablas con SQLAlchemy

Si necesitas recrear las tablas usando los modelos de SQLAlchemy:

```bash
python -m app.create_tables
```

## 🔗 Endpoints de la API

### Health Checks

- `GET /health` - Estado general de la aplicación
- `GET /health/db` - Estado de la conexión a base de datos

### Autenticación

- `POST /api/v1/auth/register` - Registrar nuevo usuario
- `POST /api/v1/auth/login` - Iniciar sesión
- `GET /api/v1/auth/me` - Obtener información del usuario actual

### Simulaciones

- `POST /api/v1/simulation/run` - Ejecutar una nueva simulación
- `GET /api/v1/simulation/history` - Obtener historial de simulaciones

## 🔧 Configuración Adicional

### Variables de Entorno (.env)

```env
# Base de datos
DATABASE_URL=mysql+aiomysql://trinity_user:trinity_pass_2026@localhost:3306/simulador_trinity

# Seguridad
SECRET_KEY=tu_clave_secreta_super_segura_cambiar_en_produccion
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Aplicación
DEBUG=True
```

### CORS

El backend está configurado para aceptar peticiones desde cualquier origen (`*`). En producción, configura los orígenes específicos:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://tu-dominio.com"],
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🧪 Testing

```bash
# Verificar que la base de datos está funcionando
curl http://localhost:8000/health/db

# Ver documentación interactiva
# Abrir en el navegador: http://localhost:8000/docs
```

## 📝 Migraciones de Base de Datos

Para proyectos en producción, se recomienda usar Alembic:

```bash
# Instalar Alembic
pip install alembic

# Inicializar Alembic
alembic init alembic

# Crear una migración
alembic revision --autogenerate -m "descripción"

# Aplicar migraciones
alembic upgrade head
```

## 🐛 Solución de Problemas

### El contenedor MySQL no inicia

```bash
# Ver logs del contenedor
docker-compose logs mysql

# Verificar que el puerto 3306 no esté en uso
lsof -i :3306
```

### Error de conexión a la base de datos

1. Verificar que MySQL esté corriendo: `docker-compose ps`
2. Verificar las credenciales en `.env`
3. Verificar que el puerto 3306 esté accesible

### Reinstalar dependencias

```bash
pip install --upgrade --force-reinstall -r requirements.txt
```

## 📚 Recursos Adicionales

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Docker Compose](https://docs.docker.com/compose/)
