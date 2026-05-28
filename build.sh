#!/bin/bash
echo "============================================"
echo "  JuanVaPan MVP - Generador de Ejecutable (Linux)"
echo "============================================"
echo ""

# Activar entorno virtual si existe
if [ -d "venv" ]; then
    echo "Activando entorno virtual (venv)..."
    source venv/bin/activate
elif [ -d ".venv" ]; then
    echo "Activando entorno virtual (.venv)..."
    source .venv/bin/activate
fi

echo "Instalando dependencias..."
pip install -r requirements.txt
echo ""

echo "Generando ejecutable con PyInstaller..."
# Usamos el archivo .spec existente para asegurar la compatibilidad
pyinstaller --clean JuanVaPan.spec
echo ""

echo "============================================"
echo "  Ejecutable generado en: dist/JuanVaPan"
echo "  Para ejecutarlo, usa: ./dist/JuanVaPan"
echo "============================================"
