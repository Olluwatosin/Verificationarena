# VeriFlow

Multi-tenant verification case management system built with Django and React.

## Tech Stack

### Backend
- Django 4.2 (LTS)
- Django REST Framework
- PostgreSQL
- Redis
- Celery (Worker + Beat)
- JWT Authentication

### Frontend
- React 18
- TypeScript
- Vite
- TailwindCSS
- Axios
- React Router
- Zustand (UI state)
- TanStack Query (Server state)

## Architecture

### Multi-Tenancy
- **Shared schema approach**: Single PostgreSQL database
- **Company-scoped data**: Every tenant model has a `company` ForeignKey
- **Middleware enforcement**: `CompanyScopingMiddleware` attaches `company_id` to every request
- **Service layer isolation**: All business logic enforces company scoping

### API Versioning
- All routes prefixed with `/api/v1/`
- DRF namespace versioning enabled from day one

### Django Apps
- `core` - Shared utilities, middleware, base models
- `companies` - Company/tenant management
- `users` - Authentication and user management
- `permissions` - Role-based access control
- `verification` - Verification workflows
- `cases` - Case management with FSM
- `assignments` - Freelancer assignment logic
- `financial` - Billing and payments
- `documents` - Document storage and management
- `audit` - Audit trail logging
- `reports` - Report generation
- `notifications` - Email/SMS notifications

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Git

### Quick Start

#### Linux/macOS
```bash
# Clone the repository
git clone <repository-url>
cd veriflow

# Run initialization script
chmod +x scripts/init.sh
./scripts/init.sh
```

#### Windows
```cmd
# Clone the repository
git clone <repository-url>
cd veriflow

# Run initialization script
scripts\init.bat
```

### Manual Setup

1. **Copy environment file**
```bash
cp .env.example .env
```

2. **Build containers**
```bash
docker-compose build
```

3. **Start services**
```bash
docker-compose up -d
```

4. **Run migrations**
```bash
docker-compose exec backend python manage.py migrate
```

5. **Seed database**
```bash
docker-compose exec backend python manage.py seed_data
```

## Access Points

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000/api/v1/
- **API Documentation**: http://localhost:8000/api/docs/
- **Django Admin**: http://localhost:8000/admin/

## Default Credentials

### Superadmin
- Username: `admin`
- Password: `admin123`

### Test Users
- Usernames: `user1_1`, `user1_2`, `user2_1`, `user2_2`, `user3_1`, `user3_2`
- Password: `password123`

## Development

### Backend Commands

```bash
# Create new Django app
docker-compose exec backend python manage.py startapp app_name

# Make migrations
docker-compose exec backend python manage.py makemigrations

# Run migrations
docker-compose exec backend python manage.py migrate

# Create superuser
docker-compose exec backend python manage.py createsuperuser

# Django shell
docker-compose exec backend python manage.py shell

# Run tests
docker-compose exec backend python manage.py test
```

### Frontend Commands

```bash
# Install dependencies
docker-compose exec frontend npm install

# Run dev server
docker-compose exec frontend npm run dev

# Build for production
docker-compose exec frontend npm run build
```

### Docker Commands

```bash
# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend

# Stop all services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Rebuild specific service
docker-compose build backend

# Restart specific service
docker-compose restart backend
```

## Project Structure

```
veriflow/
├── backend/
│   ├── apps/
│   │   ├── core/
│   │   ├── companies/
│   │   ├── users/
│   │   ├── permissions/
│   │   ├── verification/
│   │   ├── cases/
│   │   ├── assignments/
│   │   ├── financial/
│   │   ├── documents/
│   │   ├── audit/
│   │   ├── reports/
│   │   └── notifications/
│   ├── config/
│   │   ├── settings/
│   │   │   ├── base.py
│   │   │   ├── dev.py
│   │   │   └── prod.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── celery.py
│   ├── requirements/
│   │   ├── base.txt
│   │   ├── dev.txt
│   │   └── prod.txt
│   └── manage.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── store/
│   │   ├── types/
│   │   ├── utils/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── public/
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── tsconfig.json
├── docker/
│   ├── Dockerfile.backend
│   └── Dockerfile.frontend
├── scripts/
│   ├── init.sh
│   └── init.bat
├── docker-compose.yml
├── .env.example
└── README.md
```

## Documentation Standards

All code follows strict documentation standards:
- Module-level docstrings for every file
- Google-style docstrings for all functions/methods
- JSDoc comments for React components
- Type hints for all Python functions
- TypeScript interfaces for all data structures

See the project documentation standards document for full details.

## Git Workflow

### Branch Strategy
- `main` - Production-ready code (protected)
- `develop` - Integration branch (protected)
- `feature/*` - New features
- `fix/*` - Bug fixes
- `hotfix/*` - Urgent production fixes
- `release/*` - Pre-release staging

### Commit Convention
Follow Conventional Commits:
```bash
feat(cases): add SLA deadline calculation
fix(auth): resolve token refresh issue
docs(readme): update setup instructions
```

See [docs/GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md) for detailed guidelines.

### Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## Testing

### Backend Tests
```bash
# Run all tests
docker-compose exec backend pytest

# Run with coverage
docker-compose exec backend pytest --cov=apps --cov-report=html

# Run specific test
docker-compose exec backend pytest apps/core/tests.py
```

### Frontend Tests
```bash
# Run linter
docker-compose exec frontend npm run lint

# Type check
docker-compose exec frontend npx tsc --noEmit
```

## CI/CD

GitHub Actions automatically runs on every push and PR:
- Django system checks
- Database migrations
- Backend tests with 80% coverage requirement
- Frontend TypeScript checks
- Frontend linting
- Secret scanning

See [.github/workflows/ci.yml](.github/workflows/ci.yml) for pipeline configuration.

## License

Proprietary - All rights reserved
