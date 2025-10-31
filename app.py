import sqlite3
from flask import Flask, render_template, request, redirect, url_for, g

app = Flask(__name__)
DATABASE = "citas.db"

# -----------------------------
# FUNCIONES DE BASE DE DATOS
# -----------------------------
def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    """Crea las tablas necesarias"""
    with sqlite3.connect(DATABASE) as conn:
        c = conn.cursor()
        # Tabla de usuarios
        c.execute("""
            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT UNIQUE,
                clave TEXT,
                nombre TEXT,
                apellido TEXT,
                telefono TEXT,
                correo TEXT
            )
        """)
        # Usuario admin por defecto
        c.execute("SELECT * FROM usuarios WHERE usuario='admin'")
        if not c.fetchone():
            c.execute("INSERT INTO usuarios (usuario, clave, nombre, apellido, telefono, correo) VALUES (?, ?, ?, ?, ?, ?)",
                      ("admin", "1234", "Administrador", "Sistema", "000000000", "admin@correo.com"))

        # Tabla de citas
        c.execute("""
            CREATE TABLE IF NOT EXISTS citas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                usuario TEXT,
                fecha TEXT,
                hora TEXT,
                motivo TEXT
            )
        """)
        conn.commit()


# -----------------------------
# RUTAS
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        usuario = request.form["usuario"]
        clave = request.form["clave"]

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE usuario=? AND clave=?", (usuario, clave))
        user = cursor.fetchone()

        if user:
            return redirect(url_for("home", usuario=usuario))
        else:
            error = "Usuario o contraseña incorrectos"
    return render_template("login.html", error=error)


@app.route("/registrar", methods=["GET", "POST"])
def registrar():
    mensaje = None
    if request.method == "POST":
        usuario = request.form["usuario"]
        clave = request.form["clave"]
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        telefono = request.form["telefono"]
        correo = request.form["correo"]

        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO usuarios (usuario, clave, nombre, apellido, telefono, correo)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (usuario, clave, nombre, apellido, telefono, correo))
            conn.commit()
            mensaje = "Usuario registrado correctamente. Ahora puedes iniciar sesión."
        except sqlite3.IntegrityError:
            mensaje = "El nombre de usuario ya existe. Intenta con otro."

    return render_template("registrar.html", mensaje=mensaje)


@app.route("/home")
def home():
    usuario = request.args.get("usuario", "Invitado")
    return render_template("home.html", usuario=usuario)


@app.route("/nueva_cita", methods=["GET", "POST"])
def nueva_cita():
    usuario = request.args.get("usuario")
    mensaje = None
    if request.method == "POST":
        fecha = request.form["fecha"]
        hora = request.form["hora"]
        motivo = request.form["motivo"]

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO citas (usuario, fecha, hora, motivo) VALUES (?, ?, ?, ?)",
                       (usuario, fecha, hora, motivo))
        conn.commit()
        mensaje = "Cita reservada correctamente."
    return render_template("nueva_cita.html", usuario=usuario, mensaje=mensaje)


@app.route("/ver_citas")
def ver_citas():
    usuario = request.args.get("usuario")
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT fecha, hora, motivo FROM citas WHERE usuario=?", (usuario,))
    citas = cursor.fetchall()
    return render_template("citas.html", usuario=usuario, citas=citas)


@app.route("/logout")
def logout():
    return redirect(url_for("login"))


# -----------------------------
# EJECUCIÓN
# -----------------------------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
