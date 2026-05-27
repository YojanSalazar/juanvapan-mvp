# JuanVaPan MVP

Sistema de Punto de Venta para panadería.

## Requisitos

- Python 3.9+
- pip

## Instalación

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python app.py
```

Se abrirá automáticamente en el navegador en `http://localhost:5000`.

## Usuarios por defecto

| Usuario | Contraseña | Rol    |
|---------|-----------|--------|
| admin   | admin123  | admin  |
| cajero1 | cajero123 | cajero |

## Funcionalidades

- **Login**: Autenticación con usuario y contraseña
- **Punto de Venta**: Selección de productos, carrito de compras, registro de ventas
- **Inventario**: Consulta de stock, filtros por categoría y nombre, alertas de stock bajo

## Generar ejecutable (.exe)

En Windows, ejecutar:

```bash
build.bat
```

El ejecutable se genera en `dist/JuanVaPan.exe`.

## Estructura

```
juanvapan-mvp/
├── app.py              # Aplicación Flask principal
├── backend.py          # Endpoints API
├── database.py         # Base de datos SQLite3
├── static/
│   ├── css/style.css   # Estilos
│   └── js/             # JavaScript (app, auth, punto_venta, inventario)
├── templates/          # Páginas HTML
├── db/                 # Base de datos SQLite (auto-generada)
├── requirements.txt    # Dependencias
├── build.bat           # Script para generar .exe
└── README.md
```
