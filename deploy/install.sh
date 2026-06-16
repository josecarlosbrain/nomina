#!/bin/bash
set -e

echo "=== Instalación Nómina ==="

# 1. Cargar imágenes Docker
echo "[1/3] Cargando imágenes Docker..."
docker load < nomina-images.tar.gz

# 2. Configurar IP del servidor
read -p "IP o dominio del servidor (dejar vacío para localhost): " SERVER_IP
export SERVER_IP=${SERVER_IP:-localhost}

# 3. Levantar servicios
echo "[2/3] Levantando servicios..."
docker compose up -d

# 4. Esperar a que la BD esté lista y ejecutar migraciones
echo "[3/3] Ejecutando migraciones y seed..."
sleep 5
docker compose exec backend python -m alembic upgrade head
docker compose exec backend python -m scripts.seed_admin

echo ""
echo "=== Instalación completa ==="
echo "Frontend: http://${SERVER_IP}:3000"
echo "Backend:  http://${SERVER_IP}:8765"
echo "API Docs: http://${SERVER_IP}:8765/docs"
echo ""
echo "Credenciales:"
echo "  Email:    admin@nomina.local"
echo "  Password: Admin123!"
