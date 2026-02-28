# VeriFlow - Quick Reference Card

## 🌐 URLs
- Frontend: http://localhost:5173
- Backend: http://localhost:8000/api/v1/
- API Docs: http://localhost:8000/api/docs/
- Admin: http://localhost:8000/admin/

## 🔑 Credentials
- Superadmin: `admin` / `admin123`
- Users: `user1_1`, `user1_2`, etc. / `password123`

## 🐳 Docker Commands
```bash
docker-compose ps              # Status
docker-compose logs -f         # All logs
docker-compose logs -f backend # Backend logs
docker-compose restart backend # Restart service
docker-compose down            # Stop all
docker-compose up -d           # Start all
```

## 🐍 Django Commands
```bash
docker-compose exec backend python manage.py makemigrations
docker-compose exec backend python manage.py migrate
docker-compose exec backend python manage.py shell
docker-compose exec backend python manage.py createsuperuser
docker-compose exec backend python manage.py seed_data
```

## ⚛️ Frontend Commands
```bash
docker-compose exec frontend npm install <package>
docker-compose exec frontend npm run build
```

## 🧪 Test API
```bash
# Get token
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# Health check
curl http://localhost:8000/api/v1/health/
```

## 📁 Key Files
- `backend/config/settings/base.py` - Django settings
- `backend/config/urls.py` - URL routing
- `backend/apps/*/models.py` - Database models
- `frontend/src/App.tsx` - React app
- `frontend/src/services/api.ts` - API client
- `.env` - Environment variables

## 🎯 Ready to Build!
All services running ✅
Database seeded ✅
Multi-tenancy active ✅
JWT auth working ✅
