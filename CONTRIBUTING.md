# Contributing to VeriFlow

Thank you for your interest in contributing to VeriFlow! This document provides guidelines and instructions for contributing.

## Table of Contents
- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Workflow](#development-workflow)
- [Coding Standards](#coding-standards)
- [Commit Guidelines](#commit-guidelines)
- [Pull Request Process](#pull-request-process)
- [Testing](#testing)

## Code of Conduct

- Be respectful and professional
- Focus on constructive feedback
- Help others learn and grow
- Maintain confidentiality of proprietary information

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Git
- GitHub account with repository access

### Setup
```bash
# Clone repository
git clone https://github.com/your-org/veriflow.git
cd veriflow

# Copy environment file
cp .env.example .env

# Start services
docker-compose up -d

# Run migrations
docker-compose exec backend python manage.py migrate

# Seed test data
docker-compose exec backend python manage.py seed_data
```

## Development Workflow

### 1. Create Feature Branch
```bash
git checkout develop
git pull origin develop
git checkout -b feature/your-feature-name
```

### 2. Make Changes
- Write code following project standards
- Add tests for new functionality
- Update documentation as needed

### 3. Test Locally
```bash
# Backend tests
docker-compose exec backend pytest

# Frontend checks
docker-compose exec frontend npm run lint
docker-compose exec frontend npm run build
```

### 4. Commit Changes
```bash
git add .
git commit -m "feat(scope): description"
```

### 5. Push and Create PR
```bash
git push origin feature/your-feature-name
```
Then create a Pull Request on GitHub.

## Coding Standards

### Python/Django
- Follow PEP 8 style guide
- Use Black for code formatting
- Maximum line length: 100 characters
- Use type hints for all functions
- Write docstrings for all modules, classes, and functions (Google style)

Example:
```python
def create_case(company_id: UUID, data: dict) -> Case:
    """
    Creates a new case for the specified company.
    
    Args:
        company_id (UUID): The company's unique identifier
        data (dict): Case data including title, description, etc.
        
    Returns:
        Case: The newly created case instance
        
    Raises:
        ValidationError: If data is invalid
        PermissionDenied: If user lacks permission
    """
    # Implementation
```

### TypeScript/React
- Use TypeScript for all new code
- Follow ESLint configuration
- Use functional components with hooks
- Write JSDoc comments for components

Example:
```typescript
/**
 * CaseList
 * 
 * Displays a paginated list of cases for the current company.
 * Supports filtering by status and search.
 * 
 * @param filters - Optional filter criteria
 */
const CaseList = ({ filters }: CaseListProps) => {
  // Implementation
};
```

### General
- Keep functions small and focused
- Use meaningful variable names
- Avoid magic numbers (use named constants)
- Comment complex logic, not obvious code
- Write self-documenting code

## Commit Guidelines

Follow Conventional Commits specification:

```
<type>(<scope>): <subject>
```

### Types
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Formatting, no logic change
- `refactor`: Code restructure
- `test`: Adding/updating tests
- `chore`: Build process, tooling
- `ci`: CI/CD configuration

### Examples
```bash
feat(cases): add SLA deadline auto-calculation
fix(auth): resolve token refresh issue
docs(readme): update setup instructions
test(users): add unit tests for user creation
```

See [docs/GIT_WORKFLOW.md](docs/GIT_WORKFLOW.md) for detailed guidelines.

## Pull Request Process

### Before Creating PR
1. Ensure all tests pass locally
2. Update documentation if needed
3. Add/update tests for your changes
4. Rebase on latest develop branch
5. Self-review your code

### PR Requirements
- Descriptive title following commit convention
- Complete PR template
- All CI checks passing
- At least 1 approval from code owner
- No merge conflicts
- Test coverage ≥ 80%

### PR Review Process
1. Automated checks run (CI/CD)
2. Code review by team member(s)
3. Address review comments
4. Re-request review if needed
5. Merge after approval

### After Merge
- Delete feature branch
- Verify deployment to staging (if applicable)
- Monitor for issues

## Testing

### Backend Testing
```bash
# Run all tests
docker-compose exec backend pytest

# Run specific test file
docker-compose exec backend pytest apps/cases/tests/test_models.py

# Run with coverage
docker-compose exec backend pytest --cov=apps --cov-report=html

# Run specific test
docker-compose exec backend pytest apps/cases/tests/test_models.py::TestCaseModel::test_create_case
```

### Frontend Testing
```bash
# Run linter
docker-compose exec frontend npm run lint

# Type check
docker-compose exec frontend npx tsc --noEmit

# Build check
docker-compose exec frontend npm run build
```

### Test Requirements
- All new features must have tests
- Bug fixes must include regression tests
- Maintain minimum 80% code coverage
- Tests must be deterministic (no flaky tests)
- Use meaningful test names

### Test Structure
```python
# Backend test example
def test_create_case_with_valid_data():
    """Test case creation with valid data succeeds."""
    # Arrange
    company = CompanyFactory()
    data = {"title": "Test Case", "description": "Test"}
    
    # Act
    case = CaseService.create_case(company.id, data)
    
    # Assert
    assert case.title == "Test Case"
    assert case.company == company
```

## Documentation

### When to Update Documentation
- Adding new features
- Changing existing behavior
- Adding new environment variables
- Modifying API endpoints
- Changing deployment process

### Documentation Locations
- `README.md` - Project overview and setup
- `docs/` - Detailed documentation
- Code comments - Complex logic explanation
- API docs - Endpoint documentation (Swagger)

## Questions?

- Check existing documentation
- Search closed issues/PRs
- Ask in team chat
- Create a discussion on GitHub

## License

By contributing, you agree that your contributions will be licensed under the project's proprietary license.
