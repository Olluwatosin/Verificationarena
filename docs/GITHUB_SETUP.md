# GitHub Repository Setup Guide

## Step 1: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `veriflow`
3. Visibility: **Private**
4. **DO NOT** initialize with README (we already have one)
5. **DO NOT** add .gitignore (we already have one)
6. **DO NOT** add license (we already have one)
7. Click "Create repository"

## Step 2: Initialize Local Repository

```bash
cd c:\Users\salam\Desktop\VeriFlow

# Initialize git (if not already done)
git init

# Add all files
git add .

# Initial commit
git commit -m "chore: initial project scaffold"

# Add remote (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/veriflow.git

# Push to main
git branch -M main
git push -u origin main
```

## Step 3: Create Develop Branch

```bash
# Create and push develop branch
git checkout -b develop
git push -u origin develop
```

## Step 4: Set Branch Protection Rules

### Protect Main Branch

1. Go to repository Settings → Branches
2. Click "Add rule"
3. Branch name pattern: `main`
4. Enable:
   - ✅ Require a pull request before merging
   - ✅ Require approvals (minimum: 1)
   - ✅ Dismiss stale pull request approvals when new commits are pushed
   - ✅ Require status checks to pass before merging
   - ✅ Require branches to be up to date before merging
   - ✅ Status checks: Select "Backend Tests & Checks", "Frontend Checks", "Secret Scanning"
   - ✅ Do not allow bypassing the above settings
   - ✅ Restrict who can push to matching branches
   - ✅ Block force pushes
   - ✅ Do not allow deletions
5. Click "Create"

### Protect Develop Branch

1. Click "Add rule" again
2. Branch name pattern: `develop`
3. Enable:
   - ✅ Require a pull request before merging
   - ✅ Require approvals (minimum: 1)
   - ✅ Block force pushes
4. Click "Create"

## Step 5: Enable GitHub Features

### Secret Scanning
1. Go to Settings → Code security and analysis
2. Enable "Secret scanning"
3. Enable "Push protection"

### Dependabot
1. In same section, enable "Dependabot alerts"
2. Enable "Dependabot security updates"

### Actions
1. Go to Settings → Actions → General
2. Workflow permissions: "Read and write permissions"
3. Allow GitHub Actions to create and approve pull requests: ✅

## Step 6: Add Collaborators (Optional)

1. Go to Settings → Collaborators
2. Click "Add people"
3. Enter GitHub username or email
4. Select role (Write, Maintain, or Admin)

## Step 7: Configure Repository Settings

### General Settings
1. Go to Settings → General
2. Features:
   - ✅ Issues
   - ✅ Projects
   - ✅ Wiki (optional)
   - ✅ Discussions (optional)

### Pull Requests
1. Scroll to "Pull Requests" section
2. Enable:
   - ✅ Allow squash merging
   - ✅ Allow auto-merge
   - ✅ Automatically delete head branches

## Step 8: Verify Setup

```bash
# Check remotes
git remote -v

# Check branches
git branch -a

# Verify CI runs
git checkout develop
git checkout -b feature/test-ci
echo "# Test" >> test.md
git add test.md
git commit -m "test(ci): verify CI pipeline"
git push origin feature/test-ci
```

Then create a PR on GitHub and verify:
- CI pipeline runs automatically
- All checks pass
- Branch protection prevents direct merge

## Step 9: Clean Up Test

After verifying CI works:
```bash
# Delete test branch locally
git checkout develop
git branch -D feature/test-ci

# Delete test branch remotely
git push origin --delete feature/test-ci
```

## Repository URLs

After setup, your repository will be accessible at:
- HTTPS: `https://github.com/YOUR_USERNAME/veriflow.git`
- SSH: `git@github.com:YOUR_USERNAME/veriflow.git`

## Troubleshooting

### Authentication Issues
If you get authentication errors:

**Option 1: Personal Access Token**
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Select scopes: repo, workflow
4. Use token as password when pushing

**Option 2: SSH Key**
```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add to SSH agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# Copy public key
cat ~/.ssh/id_ed25519.pub

# Add to GitHub: Settings → SSH and GPG keys → New SSH key
```

Then use SSH URL:
```bash
git remote set-url origin git@github.com:YOUR_USERNAME/veriflow.git
```

### CI Failing
If CI fails on first run:
1. Check .github/workflows/ci.yml syntax
2. Verify all required secrets are set
3. Check Actions tab for detailed error logs

### Branch Protection Not Working
1. Ensure you have admin access to repository
2. Verify status check names match workflow job names
3. Wait for first CI run to complete before adding status checks

## Next Steps

After setup is complete:
1. All team members clone repository
2. Create feature branches from develop
3. Follow Git workflow in docs/GIT_WORKFLOW.md
4. Create PRs for all changes
5. Maintain 80%+ test coverage
