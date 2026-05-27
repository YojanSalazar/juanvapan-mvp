from flask import Blueprint, request, jsonify
import uuid
import bcrypt
from database import (
    get_user_by_username,
    get_products,
    get_product,
    get_inventario,
    create_venta,
)

api = Blueprint('api', __name__)

# In-memory token store: {token_string: {user_id, rol, username}}
tokens = {}


# --------------------------------------------------------------------------- #
# 1. POST /api/login
# --------------------------------------------------------------------------- #
@api.route('/api/login', methods=['POST'])
def login():
    """Authenticate a user and return a session token."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'Datos inválidos'}), 400

    username = data.get('username', '').strip()
    password = data.get('password', '').strip()

    if not username or not password:
        return jsonify({'success': False, 'message': 'Usuario y contraseña son requeridos'}), 400

    user = get_user_by_username(username)

    if user is None:
        return jsonify({'success': False, 'message': 'Credenciales inválidas'}), 401

    if not bcrypt.checkpw(password.encode('utf-8'), user['password'].encode('utf-8')):
        return jsonify({'success': False, 'message': 'Credenciales inválidas'}), 401

    token = str(uuid.uuid4())
    tokens[token] = {
        'user_id': user['id'],
        'rol': user['rol'],
        'username': user['username'],
    }

    return jsonify({
        'success': True,
        'token': token,
        'rol': user['rol'],
        'username': user['username'],
    })


# --------------------------------------------------------------------------- #
# 2. GET /api/productos
# --------------------------------------------------------------------------- #
@api.route('/api/productos', methods=['GET'])
def productos():
    """Return a list of products, optionally filtered by category or search term."""
    categoria = request.args.get('categoria', None)
    buscar = request.args.get('buscar', None)

    products = get_products(categoria=categoria, buscar=buscar)

    return jsonify({'success': True, 'data': products})


# --------------------------------------------------------------------------- #
# 3. GET /api/productos/<id>
# --------------------------------------------------------------------------- #
@api.route('/api/productos/<int:id>', methods=['GET'])
def producto_detail(id):
    """Return a single product by its id."""
    product = get_product(id)

    if product is None:
        return jsonify({'success': False, 'message': 'Producto no encontrado'}), 404

    return jsonify({'success': True, 'data': product})


# --------------------------------------------------------------------------- #
# 4. POST /api/ventas
# --------------------------------------------------------------------------- #
@api.route('/api/ventas', methods=['POST'])
def ventas():
    """Create a new sale. Requires a valid token and a list of items."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False, 'message': 'Datos inválidos'}), 400

    token = data.get('token', '')
    items = data.get('items', [])

    # Validate token
    if token not in tokens:
        return jsonify({'success': False, 'message': 'Token inválido'}), 401

    user_info = tokens[token]

    # Validate items
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({'success': False, 'message': 'La lista de productos no puede estar vacía'}), 400

    result = create_venta(user_info['user_id'], items)

    if result is None:
        return jsonify({'success': False, 'message': 'Stock insuficiente'}), 400

    return jsonify({
        'success': True,
        'venta_id': result['venta_id'],
        'total': result['total'],
    })


# --------------------------------------------------------------------------- #
# 5. GET /api/inventario
# --------------------------------------------------------------------------- #
@api.route('/api/inventario', methods=['GET'])
def inventario():
    """Return the full inventory (all products with stock)."""
    inventory = get_inventario()

    return jsonify({'success': True, 'data': inventory})


# --------------------------------------------------------------------------- #
# 6. POST /api/validate-token
# --------------------------------------------------------------------------- #
@api.route('/api/validate-token', methods=['POST'])
def validate_token():
    """Check whether a token is still valid and return associated user info."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'success': False}), 400

    token = data.get('token', '')

    if token in tokens:
        user_info = tokens[token]
        return jsonify({
            'success': True,
            'user_id': user_info['user_id'],
            'rol': user_info['rol'],
            'username': user_info['username'],
        })

    return jsonify({'success': False})
