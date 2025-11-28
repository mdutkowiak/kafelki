@echo off
REM GitHub Setup Script for Kafelki Helper
echo ================================================
echo  Kafelki Helper - GitHub Integration Setup
echo ================================================
echo.

REM Check if Git is installed
where git >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Git is not installed!
    echo.
    echo Please install Git first:
    echo https://git-scm.com/download/win
    echo.
    echo After installation, restart this script.
    pause
    exit /b 1
)

echo [1/6] Git version:
git --version
echo.

echo [2/6] Initializing Git repository...
git init
echo.

echo [3/6] Configuring user...
set /p GIT_EMAIL="Enter your GitHub email: "
git config user.name "Maciej Dutkowiak"
git config user.email "%GIT_EMAIL%"
echo.

echo [4/6] Adding files to Git...
git add .
echo.

echo [5/6] Creating initial commit...
git commit -m "Initial commit - Kafelki Helper v1.0.0"
echo.

echo [6/6] Creating version tag...
git tag -a v1.0.0 -m "Version 1.0.0 - Initial release with modern UI"
echo.

echo ================================================
echo  Local Git repository is ready!
echo ================================================
echo.
echo Next steps:
echo 1. Create repo on GitHub: https://github.com/new
echo    Name: kafelki-helper
echo    (Do NOT initialize with README)
echo.
echo 2. Run these commands:
echo    git remote add origin https://github.com/mdutkowiak/kafelki-helper.git
echo    git branch -M main
echo    git push -u origin main
echo    git push --tags
echo.
pause
