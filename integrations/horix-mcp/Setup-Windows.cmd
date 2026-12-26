@echo off
cd /d "%~dp0"
where node >nul 2>nul || (echo Install Node.js LTS from nodejs.org first. & pause & exit /b 1)
node horix.cjs --setup
pause
