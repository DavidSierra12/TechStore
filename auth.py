from flask import Blueprint, request, jsonify, session, redirect, url_for
import bcrypt
from database.conexion import obtener_conexion

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


# ─── REGISTRO ────────────────────────────────────────────────────────────────
@auth_bp.route('/registro', methods=['POST'])
def registro():
    datos = request.get_json()

    nombre  = datos.get('nombre', '').strip()
    correo  = datos.get('correo', '').strip().lower()
    password = datos.get('password', '')

    # Validaciones básicas
    if not nombre or not correo or not password:
        return jsonify({'ok': False, 'msg': 'Todos los campos son obligatorios.'}), 400

    if len(password) < 6:
        return jsonify({'ok': False, 'msg': 'La contraseña debe tener al menos 6 caracteres.'}), 400

    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor(dictionary=True)

        # Verificar si el correo ya existe
        cursor.execute("SELECT id FROM usuarios WHERE correo = %s", (correo,))
        if cursor.fetchone():
            cursor.close()
            conexion.close()
            return jsonify({'ok': False, 'msg': 'Este correo ya está registrado.'}), 409

        # Hashear contraseña
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        cursor.execute(
            "INSERT INTO usuarios (nombre, correo, password_hash, rol) VALUES (%s, %s, %s, 'user')",
            (nombre, correo, password_hash)
        )
        conexion.commit()
        nuevo_id = cursor.lastrowid

        cursor.close()
        conexion.close()

        # Iniciar sesión automáticamente tras registro
        session['usuario_id']  = nuevo_id
        session['usuario_nombre'] = nombre
        session['usuario_rol'] = 'user'

        return jsonify({'ok': True, 'msg': f'¡Bienvenido, {nombre}!', 'rol': 'user', 'nombre': nombre}), 201

    except Exception as e:
        return jsonify({'ok': False, 'msg': f'Error al registrar: {str(e)}'}), 500


# ─── LOGIN ────────────────────────────────────────────────────────────────────
@auth_bp.route('/login', methods=['POST'])
def login():
    datos = request.get_json()

    correo   = datos.get('correo', '').strip().lower()
    password = datos.get('password', '')

    if not correo or not password:
        return jsonify({'ok': False, 'msg': 'Correo y contraseña son obligatorios.'}), 400

    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, nombre, password_hash, rol, activo FROM usuarios WHERE correo = %s",
            (correo,)
        )
        usuario = cursor.fetchone()
        cursor.close()
        conexion.close()

        if not usuario:
            return jsonify({'ok': False, 'msg': 'Correo o contraseña incorrectos.'}), 401

        if not usuario['activo']:
            return jsonify({'ok': False, 'msg': 'Tu cuenta está desactivada. Contacta al administrador.'}), 403

        # Verificar contraseña
        if not bcrypt.checkpw(password.encode('utf-8'), usuario['password_hash'].encode('utf-8')):
            return jsonify({'ok': False, 'msg': 'Correo o contraseña incorrectos.'}), 401

        # Guardar sesión
        session['usuario_id']     = usuario['id']
        session['usuario_nombre'] = usuario['nombre']
        session['usuario_rol']    = usuario['rol']

        return jsonify({
            'ok': True,
            'msg': f'¡Bienvenido, {usuario["nombre"]}!',
            'rol': usuario['rol'],
            'nombre': usuario['nombre']
        }), 200

    except Exception as e:
        return jsonify({'ok': False, 'msg': f'Error al iniciar sesión: {str(e)}'}), 500


# ─── LOGOUT ───────────────────────────────────────────────────────────────────
@auth_bp.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login_page'))


# ─── SESIÓN ACTIVA (para el frontend) ────────────────────────────────────────
@auth_bp.route('/sesion')
def sesion_activa():
    if 'usuario_id' in session:
        return jsonify({
            'loggedIn': True,
            'nombre': session['usuario_nombre'],
            'rol':    session['usuario_rol']
        })
    return jsonify({'loggedIn': False})


# ─── CREAR ADMIN (usar solo una vez desde Postman o el navegador) ─────────────
@auth_bp.route('/crear_admin', methods=['GET'])
def crear_admin():
    """
    Endpoint temporal para crear el primer admin.
    Eliminar o proteger en producción.
    Visitar: http://localhost:5000/auth/crear_admin
    """
    try:
        conexion = obtener_conexion()
        cursor   = conexion.cursor(dictionary=True)

        cursor.execute("SELECT id FROM usuarios WHERE correo = %s", ('admin@techstore.com',))
        if cursor.fetchone():
            cursor.close()
            conexion.close()
            return jsonify({'ok': False, 'msg': 'El admin ya existe.'}), 409

        password_hash = bcrypt.hashpw('Admin1234'.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute(
            "INSERT INTO usuarios (nombre, correo, password_hash, rol) VALUES (%s, %s, %s, 'admin')",
            ('Administrador', 'admin@techstore.com', password_hash)
        )
        conexion.commit()
        cursor.close()
        conexion.close()

        return jsonify({
            'ok': True,
            'msg': 'Admin creado exitosamente.',
            'correo': 'admin@techstore.com',
            'password': 'Admin1234'
        }), 201

    except Exception as e:
        return jsonify({'ok': False, 'msg': str(e)}), 500
