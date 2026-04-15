# 🚀 Guía de Despliegue — Simulador Trinity

## Arquitectura en la nube

```
┌─────────────────┐     HTTPS     ┌──────────────────┐     TCP      ┌─────────────────┐
│                 │ ─────────────► │                  │ ───────────► │                 │
│   Vercel        │               │   Render          │              │   MySQL (Aiven) │
│   (Frontend)    │               │   (Backend)       │              │   DB Remota     │
│   React + Vite  │ ◄──────────── │   FastAPI + Docker│ ◄─────────── │                 │
│                 │    JSON API   │                  │    SQL        │                 │
└─────────────────┘               └──────────────────┘              └─────────────────┘
```

---

## Paso 1 — Base de Datos MySQL en la nube (gratis)

Necesitas una base de datos MySQL remota. Opciones gratuitas:

| Proveedor | Plan gratuito | URL |
|---|---|---|
| **Aiven** (recomendado) | 1 DB MySQL gratis | https://aiven.io |
| **PlanetScale** | 1 DB gratis (5GB) | https://planetscale.com |
| **Render** | Solo PostgreSQL gratis | https://render.com |
| **Railway** | $5 crédito mensual | https://railway.app |

### Con Aiven (recomendado):

1. Crea cuenta en https://aiven.io
2. Crea un servicio **MySQL** (plan Hobbyist / Free)
3. En el dashboard, copia la **Connection URL**. Tendrá un formato como:
   ```
   mysql://avnadmin:PASSWORD@mysql-xxxxx.aivencloud.com:12345/defaultdb
   ```
4. Conviértela al formato de SQLAlchemy (cambia `mysql://` por `mysql+aiomysql://`):
   ```
   mysql+aiomysql://avnadmin:PASSWORD@mysql-xxxxx.aivencloud.com:12345/defaultdb
   ```
5. **Inicializa las tablas**: Desde el Web Console de Aiven (o con un cliente MySQL), ejecuta el contenido de `init.sql`

---

## Paso 2 — Backend en Render

### 2.1. Preparar el repositorio

Tu carpeta `simulador-trinity/` ya tiene:
- ✅ `Dockerfile` (listo para producción)
- ✅ `render.yaml` (blueprint de Render)
- ✅ `.dockerignore`

### 2.2. Crear servicio en Render

1. Ve a https://dashboard.render.com
2. **New** → **Web Service**
3. Conecta tu repositorio de GitHub/GitLab
4. Configura:
   - **Name**: `trinity-backend`
   - **Root Directory**: `simulador-trinity` (si el repo tiene ambos proyectos)
   - **Runtime**: `Docker`
   - **Plan**: `Free`

### 2.3. Variables de entorno en Render

En **Environment** → **Environment Variables**, agrega:

| Variable | Valor |
|---|---|
| `DATABASE_URL` | `mysql+aiomysql://USER:PASS@HOST:PORT/DB` (de Aiven) |
| `SECRET_KEY` | (genera una clave aleatoria segura) |
| `JWT_SECRET` | (genera otra clave aleatoria segura) |
| `ALGORITHM` | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `30` |
| `DEBUG` | `False` |
| `ALLOWED_ORIGINS` | `https://tu-app.vercel.app` (lo sabrás después del paso 3) |
| `MAILTRAP_API_TOKEN` | (tu token de Mailtrap) |
| `MAILTRAP_USE_SANDBOX` | `true` |
| `MAILTRAP_INBOX_ID` | (tu inbox id) |
| `MAILTRAP_SENDER_EMAIL` | `no-reply@simulador-trinity.com` |
| `MAILTRAP_SENDER_NAME` | `Simulador Trinity` |

> 💡 Para generar claves seguras: `python -c "import secrets; print(secrets.token_urlsafe(32))"`

### 2.4. Deploy

Click en **Create Web Service**. Render construirá el Docker y lo desplegará.

Tu backend estará en: `https://trinity-backend.onrender.com`

Verifica: `https://trinity-backend.onrender.com/health`

---

## Paso 3 — Frontend en Vercel

### 3.1. Preparar el repositorio

Tu carpeta `simulador-trinity-ui/my-app/` ya tiene:
- ✅ `vercel.json` (configuración de SPA rewrites)
- ✅ `.env.production` (plantilla de variable de API)

### 3.2. Crear proyecto en Vercel

1. Ve a https://vercel.com
2. **Add New** → **Project**
3. Importa tu repositorio de GitHub
4. Configura:
   - **Root Directory**: `simulador-trinity-ui/my-app`
   - **Framework Preset**: `Vite`
   - **Build Command**: `vite build` (auto-detectado)
   - **Output Directory**: `dist` (auto-detectado)

### 3.3. Variable de entorno en Vercel

En **Settings** → **Environment Variables**:

| Variable | Valor |
|---|---|
| `VITE_API_BASE_URL` | `https://trinity-backend.onrender.com/api/v1` |

> ⚠️ Las variables de Vite **DEBEN** empezar con `VITE_` para estar disponibles en el frontend.

### 3.4. Deploy

Click en **Deploy**. Vercel construirá y desplegará automáticamente.

Tu frontend estará en: `https://tu-app.vercel.app`

---

## Paso 4 — Conectar todo

Una vez que tengas ambas URLs:

1. **En Render** (backend): Actualiza la variable `ALLOWED_ORIGINS` con la URL de Vercel:
   ```
   ALLOWED_ORIGINS=https://tu-app.vercel.app
   ```

2. **En Vercel** (frontend): Verifica que `VITE_API_BASE_URL` apunte al backend:
   ```
   VITE_API_BASE_URL=https://trinity-backend.onrender.com/api/v1
   ```

3. **Redeploy** ambos servicios para aplicar los cambios.

---

## Verificación final

1. Abre `https://tu-app.vercel.app`
2. Login con credenciales de prueba
3. Ejecuta una simulación
4. Verifica la comparación de perfiles
5. Revisa logs en Render si hay errores

---

## Notas importantes

### Tier gratuito de Render
- El servicio **se duerme** después de 15 minutos sin tráfico
- La primera request después de dormirse tarda ~30 segundos (cold start)
- Para hackathon/demo es suficiente

### Si tienes ambos proyectos en un solo repositorio
Tanto Vercel como Render permiten configurar el **Root Directory** para indicar qué carpeta contiene cada proyecto dentro del monorepo.

### Variables de entorno sensibles
- **NUNCA** subas el archivo `.env` al repositorio
- Usa `.env.example` como referencia
- Configura los valores reales directamente en Vercel/Render

---

## Estructura de archivos para deploy

```
hackaton equipo trinity/
├── simulador-trinity/          ← Root Directory en Render
│   ├── Dockerfile              ✅ Listo
│   ├── render.yaml             ✅ Listo
│   ├── .dockerignore           ✅ Listo
│   ├── .env.example            ✅ Referencia
│   ├── requirements.txt
│   └── app/
│       └── ...
│
└── simulador-trinity-ui/
    └── my-app/                 ← Root Directory en Vercel
        ├── vercel.json         ✅ Listo
        ├── .env.production     ✅ Plantilla
        ├── package.json
        └── src/
            └── ...
```
