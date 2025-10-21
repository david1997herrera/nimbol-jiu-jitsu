#!/bin/bash

# Script de construcción para Nimbol Brazilian Jiu Jitsu
echo "🐳 Construyendo aplicación Nimbol Brazilian Jiu Jitsu..."

# Limpiar contenedores y volúmenes existentes
echo "🧹 Limpiando contenedores y volúmenes existentes..."
docker-compose down -v

# Construir la imagen
echo "🔨 Construyendo imagen Docker..."
docker-compose build --no-cache

# Ejecutar la aplicación
echo "🚀 Iniciando aplicación..."
docker-compose up -d

# Mostrar logs
echo "📋 Mostrando logs de la aplicación..."
docker-compose logs -f nimbol-app
