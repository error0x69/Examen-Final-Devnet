import argparse
import hashlib
import hmac
import os
import sqlite3
from datetime import datetime
from getpass import getpass
from pathlib import Path

DB = Path(__file__).with_name("usuarios.db")
ITERACIONES = 600000

def generar_hash(clave):
    sal = os.urandom(16)
    resultado = hashlib.pbkdf2_hmac("sha256", clave.encode(), sal, ITERACIONES)
    return "pbkdf2_sha256${}${}${}".format(ITERACIONES, sal.hex(), resultado.hex())

def comprobar_hash(clave, registro):
    algoritmo, n, sal, esperado = registro.split("$")
    if algoritmo != "pbkdf2_sha256":
        return False
    resultado = hashlib.pbkdf2_hmac("sha256", clave.encode(), bytes.fromhex(sal), int(n))
    return hmac.compare_digest(resultado.hex(), esperado)

def inicializar():
    with sqlite3.connect(str(DB)) as con:
        con.execute("CREATE TABLE IF NOT EXISTS usuarios (id INTEGER PRIMARY KEY, usuario TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)")

def registrar(usuario, clave):
    if not usuario.strip() or not clave:
        raise ValueError("Usuario y contraseña requeridos.")
    with sqlite3.connect(str(DB)) as con:
        con.execute("INSERT INTO usuarios(usuario,password_hash) VALUES (?,?)", (usuario, generar_hash(clave)))

def validar(usuario, clave):
    with sqlite3.connect(str(DB)) as con:
        fila = con.execute("SELECT password_hash FROM usuarios WHERE usuario=?", (usuario,)).fetchone()
    return bool(fila and comprobar_hash(clave, fila[0]))

def crear_app():
    from flask import Flask, request, render_template_string
    app = Flask(__name__)
    @app.route("/", methods=["GET", "POST"])
    def acceso():
        mensaje = ""
        if request.method == "POST":
            mensaje = "Usuario validado correctamente" if validar(request.form["usuario"], request.form["clave"]) else "Credenciales incorrectas"
        return render_template_string("""
        <!doctype html><html lang="es"><meta charset="utf-8">
        <title>Examen DevNet - Acceso</title><h1>Validación de usuarios</h1>
        <form method="post"><label>Usuario <input name="usuario" required></label><br>
        <label>Contraseña <input name="clave" type="password" required></label><br>
        <button type="submit">Ingresar</button></form><p>{{ mensaje }}</p>
        <p>{{ fecha }}</p></html>""", mensaje=mensaje, fecha=datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    return app

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("accion", choices=["registrar", "validar", "listar", "servir"])
    args = parser.parse_args()
    inicializar()
    print(datetime.now().strftime("%d-%m-%Y %H:%M:%S"))
    if args.accion == "registrar":
        try:
            registrar(input("Usuario: "), getpass("Contraseña de laboratorio: "))
            print("Usuario registrado.")
        except (sqlite3.IntegrityError, ValueError) as e:
            print("No se pudo registrar:", e)
    elif args.accion == "validar":
        print("Credenciales válidas" if validar(input("Usuario: "), getpass("Contraseña: ")) else "Credenciales incorrectas")
    elif args.accion == "listar":
        with sqlite3.connect(str(DB)) as con:
            for fila in con.execute("SELECT usuario, password_hash FROM usuarios"):
                print(*fila)
    else:
        crear_app().run(host="127.0.0.1", port=5800, debug=False, threaded=False)
