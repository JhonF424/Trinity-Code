FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias primero para aprovechar cache de capas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# No copiar archivos sensibles o de desarrollo
COPY .dockerignore* ./

EXPOSE 8000

# Producción: sin --reload, con workers optimizados
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "2"]