from flask import Flask, render_template, request, session, redirect, url_for, flash
from database.conexion import obtener_conexion
from auth import auth_bp
import os

app = Flask(__name__, template_folder="template")

app.secret_key = os.environ.get('SECRET_KEY', 'techstore_secret_2026_cambiar_en_produccion')

app.register_blueprint(auth_bp)


@app.route('/')
def inicio():
    return render_template("index1.html")

@app.route('/login')
def login_page():
    return render_template("login.html")

@app.route('/productos')
def productos():
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)
    cursor.execute("SELECT * FROM productos")
    productos = cursor.fetchall()
    cursor.close()
    conexion.close()
    return render_template("productos.html", productos=productos)

@app.route('/contacto')
def contacto():
    return render_template("contacto.html")

@app.route('/catalogo')
def catalogo():
    return render_template("catalogo.html")

@app.route('/nosotros')
def nosotros():
    return render_template("nosotros.html")

@app.route('/servicios')
def servicios():
    return render_template("servicios.html")

@app.route("/registro_producto")
def registro_producto():
    return render_template("registro_producto.html")

@app.route("/guardar_producto", methods=["POST"])
def guardar_producto():
    codigo    = request.form["codigo"]
    nombre    = request.form["nombre"]
    precio    = request.form["precio"]
    categoria = request.form["categoria"]

    conexion = obtener_conexion()
    cursor = conexion.cursor()
    cursor.execute(
        "INSERT INTO productos (codigo, nombre, precio, categoria) VALUES (%s, %s, %s, %s)",
        (codigo, nombre, precio, categoria)
    )
    conexion.commit()
    cursor.close()
    conexion.close()

    return render_template(
        "respuesta.html",
        codigo=codigo,
        nombre=nombre,
        precio=precio,
        categoria=categoria
    )


@app.route("/eliminar_producto/<codigo>", methods=["GET", "POST"])
def eliminar_producto(codigo):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    if request.method == "POST":
        cursor.execute("DELETE FROM productos WHERE codigo = %s", (codigo,))
        conexion.commit()
        cursor.close()
        conexion.close()
        flash('Producto eliminado correctamente', 'danger')
        return redirect(url_for('productos'))
    else:
        cursor.execute("SELECT * FROM productos WHERE codigo = %s", (codigo,))
        producto = cursor.fetchone()
        cursor.close()
        conexion.close()
        if not producto:
            flash('Producto no encontrado', 'warning')
            return redirect(url_for('productos'))
        return render_template("eliminar_producto.html", producto=producto)


@app.route("/editar_producto/<codigo>", methods=["GET", "POST"])
def editar_producto(codigo):
    conexion = obtener_conexion()
    cursor = conexion.cursor(dictionary=True)

    if request.method == "POST":
        nombre    = request.form["nombre"]
        precio    = request.form["precio"]
        categoria = request.form["categoria"]

        cursor.execute(
            "UPDATE productos SET nombre=%s, precio=%s, categoria=%s WHERE codigo=%s",
            (nombre, precio, categoria, codigo)
        )
        conexion.commit()
        cursor.close()
        conexion.close()
        flash('Producto actualizado correctamente', 'success')
        return redirect(url_for('productos'))
    else:
        cursor.execute("SELECT * FROM productos WHERE codigo = %s", (codigo,))
        producto = cursor.fetchone()
        cursor.close()
        conexion.close()
        if not producto:
            flash('Producto no encontrado', 'warning')
            return redirect(url_for('productos'))
        return render_template("editar_producto.html", producto=producto)


app.run(debug=True)
