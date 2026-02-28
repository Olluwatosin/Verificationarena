# Git Quick Reference - VeriFlow

## Daily Commands

```bash
# Check status
git status

# Pull latest changes
git pull origin develop

# Create feature branch
git checkout -b feature/my-feature

# Stage changes
git add .

# Commit
git commit -m "feat(scope): description"

# Push
git push origin feature/my-feature
```

## Branch Management

```bash
# List branches
git branch -a

# Switch branch
git checkout develop

# Create and switch
git checkout -b feature/new-feature

# Delete local branch
git branch -d feature/old-feature

# Delete remote branch
git push origin --delete feature/old-feature

# Update branch from develop
git checkout feature/my-feature
git merge develop
```

## Commit Convention

```
feat(cases): add new feature
fix(auth): fix bug
docs(readme): update docs
style(users): format code
refactor(api): restructure
test(cases): add tests
chore(deps): update deps
ci(github): update pipeline
```

## Undo Changes

```bash
# Discard file changes
git checkout -- file.py

# Discard all changes
git reset --hard HEAD

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Undo last commit (discard changes)
git reset --hard HEAD~1
```

## View History

```bash
# Commit history
git log --oneline --graph

# Recent commits
git log -5

# Changes in file
git log -p file.py
```

## Workflow

```
develop → feature/my-feature → PR → develop → release/v1.0.0 → main
```

## PR Process

1. Create feature branch
2. Make changes & commit
3. Push to GitHub
4. Create PR
5. Get review
6. Merge after approval
7. Delete branch
