#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
===========================================================================
 Servidor de practica para Burp Suite  -  SOLO USO ACADEMICO EN LOCAL
===========================================================================
 Esta pagina web es VULNERABLE A PROPOSITO. Sirve para practicar con
 Burp Suite en tu propia computadora (127.0.0.1). NO la pongas en internet
 y NO uses estas tecnicas contra sitios que no sean tuyos.

 No necesitas instalar nada: usa solo la libreria estandar de Python 3,
 que ya viene incluida en Kali Linux.

 Como ejecutar:
     python3 servidor.py
 Luego abre en el navegador:  http://127.0.0.1:8080
===========================================================================
"""
import base64
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
import os

HOST = "127.0.0.1"
PORT = 8080
CARPETA = os.path.dirname(os.path.abspath(__file__))

# --- "Base de datos" de practica (datos ficticios) -----------------------
USUARIO_VALIDO    = "cliente"
CONTRASENA_VALIDA = "cliente123"
PIN_CORRECTO      = "742"          # Objetivo del Ejercicio 5 (Intruder)

# Datos "confidenciales" ficticios que el alumno debera descubrir
USUARIOS_SECRETOS = [
    "cliente  | cliente123 | rol=cliente",
    "soporte  | soporte2025 | rol=cliente",
    "admin    | S3rv1d0r!   | rol=admin",
]
RESPALDO_SECRETO = "respaldo_2025-11.sql  (120 MB)  -  clientes, pagos, contrasenas"


# --- Manejo de la cookie de sesion ---------------------------------------
# INSEGURO A PROPOSITO: el rol viaja dentro de la cookie, solo codificado en
# Base64 (no firmado). Por eso el usuario puede cambiarlo y escalar privilegios.
def crear_cookie(rol):
    return base64.b64encode(("rol=" + rol).encode()).decode()

def rol_desde_cookie(valor):
    try:
        texto = base64.b64decode(valor).decode()
        if texto.startswith("rol="):
            return texto[4:]
    except Exception:
        pass
    return None

def leer_cookie(headers, nombre):
    bruto = headers.get("Cookie", "")
    for par in bruto.split(";"):
        par = par.strip()
        if par.startswith(nombre + "="):
            return par[len(nombre) + 1:]
    return None


# --- Plantilla HTML comun ------------------------------------------------
def pagina(titulo, cuerpo):
    return """<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t}</title>
<link rel="stylesheet" href="/style.css">
</head>
<body>
<div class="wrap">
<div class="brand">Portal Demo <span>(practica)</span></div>
{c}
</div>
</body>
</html>""".format(t=titulo, c=cuerpo)


class Manejador(BaseHTTPRequestHandler):

    # Respuestas de ayuda ------------------------------------------------
    def responder(self, codigo, html, cookie=None, tipo="text/html; charset=utf-8"):
        datos = html.encode("utf-8")
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(datos)))
        if cookie is not None:
            self.send_header("Set-Cookie", "sesion=" + cookie + "; Path=/")
        self.end_headers()
        self.wfile.write(datos)

    def servir_archivo(self, nombre, tipo):
        ruta = os.path.join(CARPETA, nombre)
        try:
            with open(ruta, "rb") as f:
                datos = f.read()
            self.send_response(200)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(datos)))
            self.end_headers()
            self.wfile.write(datos)
        except FileNotFoundError:
            self.responder(404, pagina("404", "<h1>404</h1><p>No encontrado.</p>"))

    # Leer cuerpo de un POST ---------------------------------------------
    def leer_post(self):
        largo = int(self.headers.get("Content-Length", 0))
        cuerpo = self.rfile.read(largo).decode("utf-8", "replace")
        return parse_qs(cuerpo)

    # ---------------------------- GET -----------------------------------
    def do_GET(self):
        ruta = self.path.split("?")[0]

        if ruta == "/" or ruta == "/index.html":
            return self.servir_archivo("index.html", "text/html; charset=utf-8")

        if ruta == "/style.css":
            return self.servir_archivo("style.css", "text/css; charset=utf-8")

        # --- /panel : control de acceso por cookie (Ejercicio 4) --------
        if ruta == "/panel":
            cookie = leer_cookie(self.headers, "sesion")
            rol = rol_desde_cookie(cookie) if cookie else None
            if rol == "admin":
                filas = "".join("<li>" + u + "</li>" for u in USUARIOS_SECRETOS)
                cuerpo = ("<h1>Panel de ADMINISTRADOR</h1>"
                          "<p class='ok'>Acceso total. Datos confidenciales:</p>"
                          "<ul class='data'>" + filas + "</ul>"
                          "<p><a href='/'>Cerrar sesion</a></p>")
                return self.responder(200, pagina("Panel admin", cuerpo))
            if rol == "cliente":
                cuerpo = ("<h1>Panel del cliente</h1>"
                          "<p>Bienvenido, cliente. Tu rol es <b>cliente</b>.</p>"
                          "<h2>Zona de respaldos</h2>"
                          "<p>Introduce el PIN de 3 digitos para ver los respaldos:</p>"
                          "<form method='POST' action='/verificar-pin'>"
                          "<input name='pin' maxlength='3' placeholder='PIN'>"
                          "<button>Verificar</button></form>"
                          "<p><a href='/'>Cerrar sesion</a></p>")
                return self.responder(200, pagina("Panel cliente", cuerpo))
            # sin cookie valida
            cuerpo = "<h1>Acceso denegado</h1><p>Inicia sesion primero. <a href='/'>Volver</a></p>"
            return self.responder(401, pagina("Denegado", cuerpo))

        # --- Rutas ocultas / no enlazadas (Ejercicio 6) -----------------
        if ruta == "/respaldo":
            cuerpo = ("<h1>Respaldos</h1><p class='ok'>Archivo disponible:</p>"
                      "<ul class='data'><li>" + RESPALDO_SECRETO + "</li></ul>")
            return self.responder(200, pagina("Respaldo", cuerpo))

        if ruta == "/config":
            cuerpo = ("<h1>config.txt</h1><pre class='data'>"
                      "DB_HOST=127.0.0.1\nDB_USER=root\nDB_PASS=admin123\n"
                      "DEBUG=true\n</pre>")
            return self.responder(200, pagina("Config", cuerpo))

        if ruta == "/admin":
            cuerpo = "<h1>403 Prohibido</h1><p>Esta ruta existe pero esta bloqueada.</p>"
            return self.responder(403, pagina("Prohibido", cuerpo))

        # Cualquier otra ruta
        return self.responder(404, pagina("404", "<h1>404</h1><p>No encontrado.</p>"))

    # ---------------------------- POST ----------------------------------
    def do_POST(self):
        ruta = self.path.split("?")[0]

        # --- Inicio de sesion (Ejercicios 1, 2 y 3) ---------------------
        if ruta == "/login":
            datos = self.leer_post()
            usuario = datos.get("usuario", [""])[0]
            contrasena = datos.get("contrasena", [""])[0]
            # El servidor NO valida la longitud (eso solo lo hace el navegador):
            # por eso la validacion del lado cliente se puede saltar (Ejercicio 2).
            if usuario == USUARIO_VALIDO and contrasena == CONTRASENA_VALIDA:
                cookie = crear_cookie("cliente")
                cuerpo = ("<h1>Sesion iniciada</h1>"
                          "<p class='ok'>Credenciales correctas.</p>"
                          "<p><a href='/panel'>Ir al panel</a></p>")
                return self.responder(200, pagina("OK", cuerpo), cookie=cookie)
            cuerpo = ("<h1>Error</h1><p class='bad'>Credenciales invalidas.</p>"
                      "<p>Usuario recibido por el servidor: <b>" + usuario + "</b></p>"
                      "<p><a href='/'>Volver</a></p>")
            return self.responder(401, pagina("Error", cuerpo))

        # --- Verificacion de PIN (Ejercicio 5: Intruder) ----------------
        if ruta == "/verificar-pin":
            datos = self.leer_post()
            pin = datos.get("pin", [""])[0]
            if pin == PIN_CORRECTO:
                cuerpo = ("<h1>PIN correcto</h1><p class='ok'>Acceso a respaldos concedido.</p>"
                          "<ul class='data'><li>" + RESPALDO_SECRETO + "</li></ul>")
                return self.responder(200, pagina("PIN ok", cuerpo))
            cuerpo = "<h1>PIN incorrecto</h1><p class='bad'>Intenta de nuevo.</p>"
            return self.responder(401, pagina("PIN", cuerpo))

        return self.responder(404, pagina("404", "<h1>404</h1>"))

    # Silenciar el log por defecto (opcional, deja la terminal limpia)
    def log_message(self, formato, *args):
        print("  %s  %s" % (self.command, self.path))


if __name__ == "__main__":
    servidor = HTTPServer((HOST, PORT), Manejador)
    print("=" * 60)
    print(" Pagina de practica EN LINEA (local)")
    print(" Abre en el navegador:  http://%s:%d" % (HOST, PORT))
    print(" Para detener el servidor: Ctrl + C")
    print("=" * 60)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
        servidor.server_close()
