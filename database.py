import sys
import os
import sqlite3
from datetime import datetime

import bcrypt

# Determine BASE_DIR: when frozen (PyInstaller), use the executable's directory
# so the db/ folder remains writable. Otherwise use the current working directory.
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.abspath('.')

DB_PATH = os.path.join(BASE_DIR, 'db', 'juanvapan.db')


def get_connection():
    """Return a sqlite3 connection to DB_PATH, creating the db/ directory if needed."""
    db_dir = os.path.dirname(DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the four application tables if they do not already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            rol TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS productos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            stock INTEGER NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ventas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario_id INTEGER NOT NULL,
            total REAL NOT NULL,
            fecha_venta TEXT NOT NULL
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detalles_venta (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            venta_id INTEGER NOT NULL,
            producto_id INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            subtotal REAL NOT NULL
        )
    ''')

    conn.commit()
    conn.close()


def insert_default_users():
    """Insert the two default users (admin, cajero1) only if the usuarios table is empty."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM usuarios')
    count = cursor.fetchone()[0]

    if count == 0:
        default_users = [
            ('admin', 'admin123', 'admin'),
            ('cajero1', 'cajero123', 'cajero'),
        ]
        for username, password, rol in default_users:
            hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
            cursor.execute(
                'INSERT INTO usuarios (username, password, rol) VALUES (?, ?, ?)',
                (username, hashed, rol),
            )
        conn.commit()

    conn.close()


def insert_default_products():
    """Insert six default products only if the productos table is empty."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute('SELECT COUNT(*) FROM productos')
    count = cursor.fetchone()[0]

    if count == 0:
        default_products = [
            ('Masa Madre Artesanal', 'Panes', 8500.0, 42),
            ('Croissant de Mantequilla', 'Repostería', 3200.0, 5),
            ('Baguette Francesa', 'Panes', 4000.0, 28),
            ('Donut de Chocolate', 'Repostería', 2700.0, 15),
            ('Pan Integral', 'Panes', 5000.0, 30),
            ('Tarta de Fresa', 'Repostería', 15000.0, 8),
        ]
        for nombre, categoria, precio, stock in default_products:
            cursor.execute(
                'INSERT INTO productos (nombre, categoria, precio, stock) VALUES (?, ?, ?, ?)',
                (nombre, categoria, precio, stock),
            )
        conn.commit()

    conn.close()


def get_user_by_username(username):
    """Return a dict for the user with the given username, or None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM usuarios WHERE username = ?', (username,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return None
    return dict(row)


def get_products(categoria=None, buscar=None):
    """Return a list of product dicts, optionally filtered by categoria and/or search term."""
    conn = get_connection()
    cursor = conn.cursor()

    query = 'SELECT * FROM productos'
    params = []
    conditions = []

    if categoria:
        conditions.append('categoria = ?')
        params.append(categoria)

    if buscar:
        conditions.append('nombre LIKE ?')
        params.append(f'%{buscar}%')

    if conditions:
        query += ' WHERE ' + ' AND '.join(conditions)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_product(product_id):
    """Return a dict for the product with the given id, or None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM productos WHERE id = ?', (product_id,))
    row = cursor.fetchone()
    conn.close()
    if row is None:
        return None
    return dict(row)


def get_inventario():
    """Return all products with their stock information as a list of dicts."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM productos')
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def create_venta(usuario_id, items):
    """
    Create a sale within a transaction.

    Parameters
    ----------
    usuario_id : int
        The id of the user making the sale.
    items : list[dict]
        Each dict must have 'producto_id' (int) and 'cantidad' (int).

    Returns
    -------
    dict or None
        {'venta_id': int, 'total': float} on success, or None if stock is
        insufficient for any item.
    """
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute('BEGIN')

        total = 0.0
        details = []

        for item in items:
            producto_id = item['producto_id']
            cantidad = item['cantidad']

            cursor.execute('SELECT * FROM productos WHERE id = ?', (producto_id,))
            producto = cursor.fetchone()

            if producto is None:
                conn.rollback()
                conn.close()
                return None

            if producto['stock'] < cantidad:
                conn.rollback()
                conn.close()
                return None

            subtotal = producto['precio'] * cantidad
            total += subtotal
            details.append({
                'producto_id': producto_id,
                'cantidad': cantidad,
                'subtotal': subtotal,
            })

        fecha_venta = datetime.now().isoformat()
        cursor.execute(
            'INSERT INTO ventas (usuario_id, total, fecha_venta) VALUES (?, ?, ?)',
            (usuario_id, total, fecha_venta),
        )
        venta_id = cursor.lastrowid

        for detail in details:
            cursor.execute(
                'INSERT INTO detalles_venta (venta_id, producto_id, cantidad, subtotal) VALUES (?, ?, ?, ?)',
                (venta_id, detail['producto_id'], detail['cantidad'], detail['subtotal']),
            )
            cursor.execute(
                'UPDATE productos SET stock = stock - ? WHERE id = ?',
                (detail['cantidad'], detail['producto_id']),
            )

        conn.commit()
        conn.close()
        return {'venta_id': venta_id, 'total': total}

    except Exception:
        conn.rollback()
        conn.close()
        return None


def update_stock(producto_id, cantidad):
    """Subtract 'cantidad' from the stock of the product with the given id."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE productos SET stock = stock - ? WHERE id = ?',
        (cantidad, producto_id),
    )
    conn.commit()
    conn.close()
