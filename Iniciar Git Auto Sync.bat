@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\pythonw.exe" (
    echo Ambiente virtual nao encontrado. Consulte o README para instalar.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import customtkinter; import git_auto_sync" >nul 2>&1
if errorlevel 1 (
    echo Dependencias ausentes. Execute a instalacao descrita no README.
    pause
    exit /b 1
)
start "Git Auto Sync" ".venv\Scripts\pythonw.exe" -m git_auto_sync.main
