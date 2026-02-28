#!/bin/bash

# VeriFlow Git Initialization Script
# Initializes git repository and pushes to GitHub

echo "🔧 Initializing VeriFlow Git Repository..."

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install git first."
    exit 1
fi

# Check if already initialized
if [ -d .git ]; then
    echo "⚠️  Git repository already initialized"
    read -p "Do you want to continue? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    # Initialize git
    git init
    echo "✓ Git repository initialized"
fi

# Get GitHub username
read -p "Enter your GitHub username: " github_username

if [ -z "$github_username" ]; then
    echo "❌ GitHub username is required"
    exit 1
fi

# Add all files
echo "📦 Adding files to git..."
git add .

# Initial commit
echo "💾 Creating initial commit..."
git commit -m "chore: initial project scaffold"

# Add remote
echo "🔗 Adding remote origin..."
git remote remove origin 2>/dev/null
git remote add origin "https://github.com/$github_username/veriflow.git"

# Rename branch to main
git branch -M main

# Push to main
echo "⬆️  Pushing to main branch..."
git push -u origin main

# Create and push develop branch
echo "🌿 Creating develop branch..."
git checkout -b develop
git push -u origin develop

echo ""
echo "✅ Git repository initialized successfully!"
echo ""
echo "Next steps:"
echo "1. Go to https://github.com/$github_username/veriflow/settings/branches"
echo "2. Set up branch protection rules (see docs/GITHUB_SETUP.md)"
echo "3. Enable secret scanning in repository settings"
echo "4. Start developing with: git checkout -b feature/your-feature"
echo ""
echo "Repository URL: https://github.com/$github_username/veriflow"
