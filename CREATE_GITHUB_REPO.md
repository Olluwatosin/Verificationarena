# Create GitHub Repository - Step by Step

## Current Status
✅ Local git repository initialized
✅ Main and develop branches created
❌ GitHub repository not created yet

## Steps to Create GitHub Repository

### Step 1: Create Repository on GitHub

1. **Go to GitHub**: https://github.com/new

2. **Fill in details**:
   - Repository name: `veriflow`
   - Description: `Multi-tenant verification case management system`
   - Visibility: **Private** ✅
   - **DO NOT** check "Add a README file"
   - **DO NOT** check "Add .gitignore"
   - **DO NOT** choose a license
   - Click **"Create repository"**

### Step 2: Connect Local Repository to GitHub

After creating the repository, GitHub will show you commands. Use these:

```bash
# Add remote (replace olluwatosin with your actual username if different)
git remote add origin https://github.com/olluwatosin/veriflow.git

# Verify remote
git remote -v

# Push main branch
git checkout main
git push -u origin main

# Push develop branch
git checkout develop
git push -u origin develop
```

### Step 3: Verify on GitHub

Go to: https://github.com/olluwatosin/veriflow

You should see:
- ✅ All your files
- ✅ Two branches: main and develop
- ✅ README.md displayed

### Step 4: Set Branch Protection Rules

1. Go to: https://github.com/olluwatosin/veriflow/settings/branches

2. **Protect main branch**:
   - Click "Add rule"
   - Branch name pattern: `main`
   - Enable:
     - ✅ Require a pull request before merging
     - ✅ Require approvals (1)
     - ✅ Require status checks to pass before merging
     - ✅ Do not allow bypassing the above settings
     - ✅ Block force pushes
   - Click "Create"

3. **Protect develop branch**:
   - Click "Add rule"
   - Branch name pattern: `develop`
   - Enable:
     - ✅ Require a pull request before merging
     - ✅ Block force pushes
   - Click "Create"

### Step 5: Enable Security Features

1. Go to: https://github.com/olluwatosin/veriflow/settings/security_analysis

2. Enable:
   - ✅ Secret scanning
   - ✅ Push protection
   - ✅ Dependabot alerts
   - ✅ Dependabot security updates

### Step 6: Test Your Setup

```bash
# Create test feature branch
git checkout develop
git checkout -b feature/test-setup

# Make a small change
echo "# Test" >> TEST.md
git add TEST.md
git commit -m "test(ci): verify GitHub setup"

# Push to GitHub
git push origin feature/test-setup
```

Then:
1. Go to GitHub repository
2. Click "Pull requests" → "New pull request"
3. Base: `develop` ← Compare: `feature/test-setup`
4. Click "Create pull request"
5. Verify CI runs automatically
6. After verification, close PR and delete branch

### Step 7: Clean Up Test

```bash
# Switch back to develop
git checkout develop

# Delete local test branch
git branch -D feature/test-setup

# Delete remote test branch
git push origin --delete feature/test-setup

# Delete test file
git rm TEST.md
git commit -m "chore: remove test file"
git push origin develop
```

## Troubleshooting

### "Repository not found" Error

This means the GitHub repository doesn't exist yet. Follow Step 1 above.

### Authentication Failed

**Option 1: Personal Access Token**
1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Select scopes: `repo`, `workflow`
4. Copy token
5. Use token as password when pushing

**Option 2: GitHub CLI**
```bash
# Install GitHub CLI: https://cli.github.com/
gh auth login
```

### Wrong Remote URL

```bash
# Check current remote
git remote -v

# Update remote URL
git remote set-url origin https://github.com/olluwatosin/veriflow.git
```

## Quick Commands

```bash
# Check git status
git status

# Check current branch
git branch

# Check remote
git remote -v

# View commit history
git log --oneline --graph --all
```

## After Setup Complete

You can then:
1. Create feature branches
2. Make changes
3. Push to GitHub
4. Create pull requests
5. Collaborate with team

## Need Help?

Check these files:
- `docs/GITHUB_SETUP.md` - Detailed setup guide
- `docs/GIT_WORKFLOW.md` - Git workflow
- `CONTRIBUTING.md` - Contribution guidelines
