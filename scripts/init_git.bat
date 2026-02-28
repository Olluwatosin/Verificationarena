@echo off
REM VeriFlow Git Initialization Script for Windows
REM Initializes git repository and pushes to GitHub

echo Initializing VeriFlow Git Repository...

REM Check if git is installed
where git >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Git is not installed. Please install git first.
    exit /b 1
)

REM Check if already initialized
if exist .git (
    echo Git repository already initialized
    set /p continue="Do you want to continue? (y/n): "
    if /i not "%continue%"=="y" exit /b 1
) else (
    REM Initialize git
    git init
    echo Git repository initialized
)

REM Get GitHub username
set /p github_username="Enter your GitHub username: "

if "%github_username%"=="" (
    echo GitHub username is required
    exit /b 1
)

REM Add all files
echo Adding files to git...
git add .

REM Initial commit
echo Creating initial commit...
git commit -m "chore: initial project scaffold"

REM Add remote
echo Adding remote origin...
git remote remove origin 2>nul
git remote add origin "https://github.com/%github_username%/veriflow.git"

REM Rename branch to main
git branch -M main

REM Push to main
echo Pushing to main branch...
git push -u origin main

REM Create and push develop branch
echo Creating develop branch...
git checkout -b develop
git push -u origin develop

echo.
echo Git repository initialized successfully!
echo.
echo Next steps:
echo 1. Go to https://github.com/%github_username%/veriflow/settings/branches
echo 2. Set up branch protection rules (see docs\GITHUB_SETUP.md)
echo 3. Enable secret scanning in repository settings
echo 4. Start developing with: git checkout -b feature/your-feature
echo.
echo Repository URL: https://github.com/%github_username%/veriflow
