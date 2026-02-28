# VeriFlow - Quick Start Guide

## Prerequisites
- Docker Desktop installed and running
- Git (optional, if cloning from repository)

## Start VeriFlow in 3 Steps

### Step 1: Navigate to Project
```bash
cd c:\Users\salam\Desktop\VeriFlow
```

### Step 2: Build and Start Services
```bash
docker-compose up --build -d
```

This will:
- Build backend and frontend Docker images
- Start PostgreSQL, Redis, Django, Celery, and React
- Takes ~3-5 minutes on first run

### Step 3: Initialize Database
```bash
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py seed_data
```

## Access the Application

### URLs
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/api/v1/
- **API Documentation**: http://localhost:8000/api/docs/
- **Django Admin**: http://localhost:8000/admin/

### Login Credentials
**Superadmin**
- Username: `admin`
- Password: `admin123`

**Test Users** (3 companies, 2 users each)
- `user1_1` / `password123` (Test Company 1)
- `user1_2` / `password123` (Test Company 1)
- `user2_1` / `password123` (Test Company 2)
- `user2_2` / `password123` (Test Company 2)
- `user3_1` / `password123` (Test Company 3)
- `user3_2` / `password123` (Test Company 3)

## Useful Commands

### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Stop Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### Access Django Shell
```bash
docker-compose exec backend python manage.py shell
```

### Run Django Commands
```bash
docker-compose exec backend python manage.py <command>
```

### Access PostgreSQL
```bash
docker-compose exec postgres psql -U veriflow_user -d veriflow_db
```

## Troubleshooting

### Port Already in Use
If ports 5173, 8000, 5432, or 6379 are already in use:
1. Stop the conflicting service
2. Or edit `docker-compose.yml` to use different ports

### Database Connection Error
```bash
# Restart PostgreSQL
docker-compose restart postgres

# Wait 10 seconds, then retry migrations
docker-compose exec backend python manage.py migrate
```

### Frontend Not Loading
```bash
# Rebuild frontend
docker-compose build frontend
docker-compose restart frontend
```

### Clear Everything and Start Fresh
```bash
# Stop and remove all containers, volumes, and networks
docker-compose down -v

# Rebuild and start
docker-compose up --build -d

# Re-run migrations and seed
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py seed_data
```

## Development Workflow

### Backend Changes
- Django auto-reloads on file changes
- No restart needed for most changes
- Restart required for: new apps, middleware changes, settings changes

### Frontend Changes
- Vite hot-reloads automatically
- Changes appear instantly in browser

### Database Changes
```bash
# After modifying models
docker-compose exec backend python manage.py makemigrations
docker-compose exec backend python manage.py migrate
```

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/api/docs/
2. **Test Authentication**: Use the `/api/v1/auth/token/` endpoint
3. **Check Multi-Tenancy**: Login as different users from different companies
4. **Build Features**: Start implementing business logic in Django apps

## Need Help?

Check the full documentation:
- `README.md` - Complete project documentation
- `PROJECT_SETUP.md` - Detailed setup information
- Django apps in `backend/apps/` - Each has models, views, serializers

Happy coding! 🚀
