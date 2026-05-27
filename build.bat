@echo off
echo ============================================
echo   JuanVaPan MVP - Generador de Ejecutable
echo ============================================
echo.

echo Instalando dependencias...
pip install -r requirements.txt
echo.

echo Generando ejecutable...
pyinstaller --onefile --windowed --add-data "static;static" --add-data "templates;templates" --name JuanVaPan app.py
echo.

echo ============================================
echo   Ejecutable generado en: dist\JuanVaPan.exe
echo ============================================
pause
