# VeriFlow - Git Workflow & Conventions

## Branch Strategy (GitHub Flow)

### Main Branches

#### `main`
- **Purpose**: Production-ready code only
- **Protection**: 
  - Require pull request with 1+ reviewer
  - Require status checks to pass
  - Disallow force push
  - Disallow direct commits
- **Deployment**: Auto-deploys to production
- **Merge from**: `release/*` or `hotfix/*` only

#### `develop`
- **Purpose**: Integration branch for all features
- **Protection**:
  - Require pull request before merging
  - Disallow force push
- **Deployment**: Auto-deploys to staging
- **Merge from**: `feature/*` and `fix/*` branches

### Working Branches

#### `feature/*`
- **Purpose**: New features and enhancements
- **Naming**: `feature/short-description`
- **Examples**:
  - `feature/case-engine`
  - `feature/sla-auto-calculation`
  - `feature/user-dashboard`
- **Branch from**: `develop`
- **Merge to**: `develop`
- **Lifetime**: Delete after merge

#### `fix/*`
- **Purpose**: Bug fixes for develop branch
- **Naming**: `fix/short-description`
- **Examples**:
  - `fix/login-validation`
  - `fix/case-status-update`
- **Branch from**: `develop`
- **Merge to**: `develop`
- **Lifetime**: Delete after merge

#### `hotfix/*`
- **Purpose**: Urgent production fixes
- **Naming**: `hotfix/short-description`
- **Examples**:
  - `hotfix/security-patch`
  - `hotfix/payment-gateway`
- **Branch from**: `main`
- **Merge to**: `main` AND `develop`
- **Lifetime**: Delete after merge

#### `release/*`
- **Purpose**: Pre-release staging and testing
- **Naming**: `release/vX.Y.Z`
- **Examples**:
  - `release/v1.0.0`
  - `release/v1.1.0`
- **Branch from**: `develop`
- **Merge to**: `main` (then tag) AND back to `develop`
- **Lifetime**: Delete after merge

## Commit Convention (Conventional Commits)

### Format
```
<type>(<scope>): <subject>

<body>

<footer>
```

### Types

| Type | Purpose | Example |
|------|---------|---------|
| `feat` | New feature | `feat(cases): add SLA deadline auto-calculation` |
| `fix` | Bug fix | `fix(auth): resolve token refresh issue` |
| `docs` | Documentation only | `docs(readme): update setup instructions` |
| `style` | Formatting, no logic change | `style(users): format code with black` |
| `refactor` | Code restructure, no feature/fix | `refactor(services): extract case logic to service layer` |
| `test` | Adding or updating tests | `test(cases): add unit tests for case creation` |
| `chore` | Build process, tooling, deps | `chore(deps): upgrade Django to 4.2.11` |
| `ci` | CI/CD configuration | `ci(github): add coverage reporting` |
| `perf` | Performance improvement | `perf(queries): optimize case list query` |
| `revert` | Revert previous commit | `revert: revert "feat(cases): add SLA"` |

### Scope Examples
- `cases` - Case management
- `users` - User authentication
- `companies` - Company/tenant management
- `permissions` - RBAC system
- `api` - API endpoints
- `frontend` - React components
- `docker` - Docker configuration
- `ci` - CI/CD pipeline

### Subject Guidelines
- Use imperative mood ("add" not "added" or "adds")
- Don't capitalize first letter
- No period at the end
- Maximum 50 characters

### Body (Optional)
- Explain WHAT and WHY, not HOW
- Wrap at 72 characters
- Separate from subject with blank line

### Footer (Optional)
- Reference issues: `Closes #123`
- Breaking changes: `BREAKING CHANGE: description`

### Examples

#### Simple commit
```
feat(cases): add case status transition validation
```

#### With body
```
fix(auth): resolve JWT token expiration issue

The token refresh mechanism was not properly handling
expired access tokens. Updated the middleware to catch
token expiration and attempt refresh before returning 401.

Closes #45
```

#### Breaking change
```
feat(api): change case list endpoint response format

BREAKING CHANGE: The /api/v1/cases/ endpoint now returns
paginated results with metadata. Update frontend to handle
new response structure.
```

## Workflow Examples

### Feature Development
```bash
# Start new feature
git checkout develop
git pull origin develop
git checkout -b feature/case-assignment

# Make changes and commit
git add .
git commit -m "feat(assignments): add freelancer assignment logic"

# Push and create PR
git push origin feature/case-assignment
# Create PR on GitHub: feature/case-assignment → develop
```

### Bug Fix
```bash
# Start bug fix
git checkout develop
git pull origin develop
git checkout -b fix/case-status-bug

# Fix and commit
git add .
git commit -m "fix(cases): resolve status update race condition"

# Push and create PR
git push origin fix/case-status-bug
# Create PR on GitHub: fix/case-status-bug → develop
```

### Hotfix
```bash
# Start hotfix from main
git checkout main
git pull origin main
git checkout -b hotfix/security-patch

# Fix and commit
git add .
git commit -m "fix(auth): patch JWT vulnerability"

# Push and create PR to main
git push origin hotfix/security-patch
# Create PR on GitHub: hotfix/security-patch → main

# After merge to main, also merge to develop
git checkout develop
git pull origin develop
git merge main
git push origin develop
```

### Release
```bash
# Create release branch
git checkout develop
git pull origin develop
git checkout -b release/v1.0.0

# Bump version, update changelog
git commit -m "chore(release): prepare v1.0.0"

# Push and create PR to main
git push origin release/v1.0.0
# Create PR on GitHub: release/v1.0.0 → main

# After merge, tag the release
git checkout main
git pull origin main
git tag -a v1.0.0 -m "Release v1.0.0"
git push origin v1.0.0

# Merge back to develop
git checkout develop
git merge main
git push origin develop
```

## Pull Request Guidelines

### PR Title
- Follow commit convention format
- Example: `feat(cases): add SLA deadline calculation`

### PR Description Template
```markdown
## Description
Brief description of changes

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Comments added for complex logic
- [ ] Documentation updated
- [ ] No new warnings generated
- [ ] Tests pass locally
- [ ] Dependent changes merged

## Related Issues
Closes #123
```

### Review Requirements
- At least 1 approval required
- All CI checks must pass
- No merge conflicts
- Branch up to date with target

## Git Commands Reference

```bash
# Check current branch
git branch

# Create and switch to new branch
git checkout -b feature/my-feature

# Switch branches
git checkout develop

# Update current branch
git pull origin develop

# Stage changes
git add .
git add specific-file.py

# Commit
git commit -m "feat(scope): description"

# Push
git push origin feature/my-feature

# Merge develop into current branch
git merge develop

# Rebase current branch on develop
git rebase develop

# View commit history
git log --oneline --graph

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- file.py
git reset --hard HEAD
```

## Best Practices

1. **Commit Often**: Small, focused commits are better than large ones
2. **Pull Before Push**: Always pull latest changes before pushing
3. **Test Before Commit**: Run tests locally before committing
4. **Write Clear Messages**: Future you will thank present you
5. **Review Your Own Code**: Check diff before creating PR
6. **Keep Branches Short-Lived**: Merge within 1-2 days if possible
7. **Delete Merged Branches**: Clean up after merge
8. **Never Force Push**: To shared branches (main, develop)
9. **Rebase Feature Branches**: Keep history clean
10. **Tag Releases**: Use semantic versioning

## Troubleshooting

### Merge Conflicts
```bash
# Update your branch
git checkout feature/my-feature
git fetch origin
git merge origin/develop

# Resolve conflicts in files
# Then:
git add .
git commit -m "chore: resolve merge conflicts"
git push origin feature/my-feature
```

### Accidentally Committed to Wrong Branch
```bash
# If not pushed yet
git reset --soft HEAD~1
git stash
git checkout correct-branch
git stash pop
git add .
git commit -m "feat(scope): description"
```

### Need to Update PR After Review
```bash
# Make changes
git add .
git commit -m "fix(scope): address review comments"
git push origin feature/my-feature
# PR automatically updates
```
