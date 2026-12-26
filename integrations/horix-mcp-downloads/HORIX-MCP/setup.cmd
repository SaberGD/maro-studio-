@echo off
cd /d "%~dp0"
set "DATA="
echo Drag the HORIX-Data folder here (it is beside HORIX.exe) and press Enter.
set /p "DATA=Or press Enter for Desktop\HORIX-Data: "
if defined DATA set "DATA=%DATA:"=%"
if defined DATA (node horix.mjs --config "%DATA%" > mcp.json) else (node horix.mjs --config > mcp.json)
if errorlevel 1 (echo Install Node.js 22 or newer from nodejs.org and run setup.cmd again.) else (type mcp.json)
pause
