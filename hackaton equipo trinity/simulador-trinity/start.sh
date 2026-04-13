#!/bin/bash

# Script de inicio rápido para el proyecto Trinity
# Este script configura y levanta todo el entorno

echo "🚀 Iniciando entorno Trinity..."
echo ""

# Colores para el output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Verificar que Docker está corriendo
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Error: Docker no está corriendo${NC}"
    echo "Por favor inicia Docker Desktop y vuelve a intentar."
    exit 1
fi

echo -e "${GREEN}✅ Docker está corriendo${NC}"

# Crear archivo .env si no existe
if [ ! -f .env ]; then
    echo -e "${YELLOW}📝 Creando archivo .env...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✅ Archivo .env creado${NC}"
else
    echo -e "${GREEN}✅ Archivo .env ya existe${NC}"
fi

# Detener contenedores previos si existen
echo ""
echo -e "${YELLOW}🛑 Deteniendo contenedores previos...${NC}"
docker-compose down

# Construir e iniciar los servicios
echo ""
echo -e "${YELLOW}🏗️  Construyendo e iniciando servicios...${NC}"
docker-compose up -d --build

# Esperar a que MySQL esté listo
echo ""
echo -e "${YELLOW}⏳ Esperando a que MySQL esté listo...${NC}"
sleep 10

# Verificar el estado de los contenedores
echo ""
echo -e "${YELLOW}📊 Estado de los servicios:${NC}"
docker-compose ps

echo ""
echo -e "${GREEN}✅ ¡Entorno iniciado exitosamente!${NC}"
echo ""
echo -e "${YELLOW}📍 URLs disponibles:${NC}"
echo "   - API Backend: http://localhost:8000"
echo "   - API Docs (Swagger): http://localhost:8000/docs"
echo "   - Health Check: http://localhost:8000/health"
echo "   - DB Health Check: http://localhost:8000/health/db"
echo ""
echo -e "${YELLOW}🗄️  Conexión a MySQL:${NC}"
echo "   Host: localhost"
echo "   Puerto: 3306"
echo "   Base de datos: simulador_trinity"
echo "   Usuario: trinity_user"
echo "   Contraseña: trinity_pass_2026"
echo ""
echo -e "${YELLOW}📝 Comandos útiles:${NC}"
echo "   Ver logs: docker-compose logs -f"
echo "   Detener: docker-compose down"
echo "   Reiniciar: docker-compose restart"
echo ""
echo -e "${GREEN}🎉 ¡Listo para desarrollar!${NC}"
