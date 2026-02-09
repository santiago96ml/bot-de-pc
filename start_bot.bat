@echo off
echo ==========================================
echo      Instalando dependencias...
echo ==========================================
pip install -r requirements.txt

echo.
echo ==========================================
echo      Iniciando el Bot...
echo ==========================================
python gui_app.py
pause
