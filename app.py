import sys
import os
import webbrowser
import threading

from flask import Flask, render_template
from flask_cors import CORS
from database import init_db, insert_default_users, insert_default_products
from backend import api

# Resolve template and static folders for both normal and frozen (PyInstaller) modes.
if getattr(sys, 'frozen', False):
    template_folder = os.path.join(sys._MEIPASS, 'templates')
    static_folder = os.path.join(sys._MEIPASS, 'static')
else:
    template_folder = os.path.join(os.path.abspath('.'), 'templates')
    static_folder = os.path.join(os.path.abspath('.'), 'static')

app = Flask(__name__, template_folder=template_folder, static_folder=static_folder)
CORS(app)
app.register_blueprint(api)


@app.route('/')
def login_page():
    return render_template('login.html')


@app.route('/index')
def index_page():
    return render_template('index.html')


@app.route('/punto-venta')
def punto_venta_page():
    return render_template('punto_venta.html')


@app.route('/inventario')
def inventario_page():
    return render_template('inventario.html')


def open_browser():
    webbrowser.open('http://localhost:5000')


if __name__ == '__main__':
    init_db()
    insert_default_users()
    insert_default_products()
    print('Iniciando JuanVaPan MVP...')
    print('Abriendo navegador en http://localhost:5000')
    threading.Timer(1.5, open_browser).start()
    app.run(host='0.0.0.0', port=5000, debug=False)
