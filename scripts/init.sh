#!/bin/bash

# VeriFlow Initialization Script
# Sets up the development environment

echo "🚀 Initializing VeriFlow..."

# Copy .env.example to .env
if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env file from .env.example"
else
    echo "⚠ .env file already exists, skipping..."
fi

# Build and start Docker containers
echo "🐳 Building Docker containers..."
docker-compose build

echo "🐳 Starting Docker containers..."
docker-compose up -d postgres redis

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
sleep 5

# Run Django migrations
echo "📦 Running Django migrations..."
docker-compose run --rm backend python manage.py migrate

# Create superuser
echo "👤 Creating superuser..."
docker-compose run --rm backend python manage.py seed_data

# Start all services
echo "🚀 Starting all services..."
docker-compose up -d

echo ""
echo "✅ VeriFlow initialized successfully!"
echo ""
echo "Services running:"
echo "  - Backend API: http://localhost:8000"
echo "  - Frontend: http://localhost:5173"
echo "  - API Docs: http://localhost:8000/api/docs/"
echo "  - Django Admin: http://localhost:8000/admin/"
echo ""
echo "Default credentials:"
echo "  - Superadmin: admin / admin123"
echo "  - Test users: user1_1, user1_2, etc. / password123"
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
