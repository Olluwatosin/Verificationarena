# VeriFlow - Git & GitHub Setup Complete ✅

## What Has Been Configured

### 1. Git Configuration Files
- ✅ `.gitignore` - Comprehensive exclusions for Python, Node, secrets, and development files
- ✅ `.github/workflows/ci.yml` - CI/CD pipeline with backend tests, frontend checks, and secret scanning
- ✅ `.github/pull_request_template.md` - Standardized PR template
- ✅ `LICENSE` - Proprietary license
- ✅ `CONTRIBUTING.md` - Contribution guidelines
- ✅ `backend/pytest.ini` - Pytest configuration with 80% coverage requirement

### 2. Documentation
- ✅ `docs/GIT_WORKFLOW.md` - Complete Git workflow and branch strategy
- ✅ `docs/GITHUB_SETUP.md` - Step-by-step GitHub repository setup
- ✅ `README.md` - Updated with Git workflow, testing, and CI/CD sections

### 3. Initialization Scripts
- ✅ `scripts/init_git.sh` - Linux/macOS git initialization
- ✅ `scripts/init_git.bat` - Windows git initialization

### 4. Testing Setup
- ✅ `backend/apps/core/tests.py` - Initial test file to ensure CI passes
- ✅ Pytest configured with 80% coverage requirement
- ✅ CI pipeline runs tests automatically

## Branch Strategy

```
main (protected)
  ├── hotfix/* → merge to main + develop
  └── release/* → merge to main (tag) + develop

develop (protected)
  ├── feature/* → merge to develop
  └── fix/* → merge to develop
```

### Branch Protection Rules

**main branch:**
- Require PR with 1+ reviewer
- Require status checks to pass
- Block force push
- Block direct commits

**develop branch:**
- Require PR before merging
- Block force push

## Commit Convention

```
<type>(<scope>): <subject>

Types: feat, fix, docs, style, refactor, test, chore, ci
Scopes: cases, users, companies, permissions, api, frontend, docker, ci
```

**Examples:**
```bash
feat(cases): add SLA deadline auto-calculation
fix(auth): resolve token refresh issue
docs(readme): update setup instructions
test(users): add unit tests for user creation
chore(deps): upgrade Django to 4.2.11
```

## CI/CD Pipeline

GitHub Actions runs on every push and PR to `main` and `develop`:

### Backend Tests
1. ✅ Checkout code
2. ✅ Set up Python 3.11
3. ✅ Install dependencies
4. ✅ Run Django system checks
5. ✅ Run migrations
6. ✅ Run tests with coverage (≥80% required)
7. ✅ Upload coverage report

### Frontend Checks
1. ✅ Checkout code
2. ✅ Set up Node.js 20
3. ✅ Install dependencies
4. ✅ TypeScript check
5. ✅ Run linter
6. ✅ Build frontend

### Secret Scanning
1. ✅ Check for .env files
2. ✅ Check for AWS keys
3. ✅ Check for private keys

## How to Initialize GitHub Repository

### Option 1: Use Initialization Script (Recommended)

**Windows:**
```bash
scripts\init_git.bat
```

**Linux/macOS:**
```bash
chmod +x scripts/init_git.sh
./scripts/init_git.sh
```

### Option 2: Manual Setup

```bash
# 1. Create repository on GitHub
# Go to https://github.com/new
# Name: veriflow
# Visibility: Private
# DO NOT initialize with README, .gitignore, or license

# 2. Initialize local repository
git init
git add .
git commit -m "chore: initial project scaffold"

# 3. Add remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/veriflow.git

# 4. Push to main
git branch -M main
git push -u origin main

# 5. Create develop branch
git checkout -b develop
git push -u origin develop

# 6. Set up branch protection rules on GitHub
# See docs/GITHUB_SETUP.md for detailed instructions
```

## Development Workflow

### Start New Feature
```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature
# Make changes
git add .
git commit -m "feat(scope): description"
git push origin feature/your-feature
# Create PR on GitHub: feature/your-feature → develop
```

### Fix Bug
```bash
git checkout develop
git pull origin develop
git checkout -b fix/bug-description
# Fix bug
git add .
git commit -m "fix(scope): description"
git push origin fix/bug-description
# Create PR on GitHub: fix/bug-description → develop
```

### Hotfix Production
```bash
git checkout main
git pull origin main
git checkout -b hotfix/critical-fix
# Fix issue
git add .
git commit -m "fix(scope): critical fix description"
git push origin hotfix/critical-fix
# Create PR on GitHub: hotfix/critical-fix → main
# After merge to main, also merge to develop
```

## Testing

### Run Tests Locally

**Backend:**
```bash
# All tests
docker-compose exec backend pytest

# With coverage
docker-compose exec backend pytest --cov=apps --cov-report=html

# Specific test
docker-compose exec backend pytest apps/core/tests.py
```

**Frontend:**
```bash
# Linter
docker-compose exec frontend npm run lint

# Type check
docker-compose exec frontend npx tsc --noEmit

# Build
docker-compose exec frontend npm run build
```

## Files That Should NEVER Be Committed

- ❌ `.env` (use `.env.example` instead)
- ❌ `*.key`, `*.pem` (private keys)
- ❌ `db.sqlite3` (local database)
- ❌ `node_modules/` (dependencies)
- ❌ `__pycache__/` (Python cache)
- ❌ Credentials or secrets of any kind

## Environment Variables

Always update `.env.example` when adding new environment variables:

```bash
# Add new variable to .env
echo "NEW_VARIABLE=value" >> .env

# Add to .env.example (without real value)
echo "NEW_VARIABLE=" >> .env.example

# Commit .env.example
git add .env.example
git commit -m "chore(config): add NEW_VARIABLE to env example"
```

## Pull Request Checklist

Before creating PR:
- [ ] All tests pass locally
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] `.env.example` updated if needed
- [ ] Commit messages follow convention
- [ ] Branch rebased on latest develop
- [ ] Self-review completed

## Useful Git Commands

```bash
# Check status
git status

# View branches
git branch -a

# Switch branch
git checkout develop

# Create new branch
git checkout -b feature/my-feature

# Update current branch
git pull origin develop

# View commit history
git log --oneline --graph

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- file.py
```

## Next Steps

1. **Create GitHub Repository**
   - Follow instructions in `docs/GITHUB_SETUP.md`
   - Or run `scripts/init_git.bat` (Windows) or `scripts/init_git.sh` (Linux/macOS)

2. **Set Branch Protection Rules**
   - Protect `main` branch
   - Protect `develop` branch
   - Enable required status checks

3. **Enable GitHub Features**
   - Secret scanning
   - Dependabot alerts
   - GitHub Actions

4. **Start Development**
   - Create feature branch from develop
   - Make changes
   - Create PR
   - Get review
   - Merge after approval

## Documentation

- `docs/GIT_WORKFLOW.md` - Detailed Git workflow
- `docs/GITHUB_SETUP.md` - GitHub setup instructions
- `CONTRIBUTING.md` - Contribution guidelines
- `.github/workflows/ci.yml` - CI/CD configuration

## Support

For questions about Git workflow:
1. Check `docs/GIT_WORKFLOW.md`
2. Review closed PRs for examples
3. Ask team members

---

**Git version control is ready!** 🚀

Initialize your GitHub repository and start collaborating!
