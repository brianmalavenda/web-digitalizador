"""Web del proyecto Digitalizador: páginas informativas del ecosistema de digitalización."""
import os

from flask import Flask, jsonify, render_template

PAGINAS = [
    ("ecosistema", "Ecosistema"),
    ("android", "App Android"),
    ("escritorio", "App de escritorio"),
    ("hemeroteca", "Hemeroteca web"),
    ("fundamentos", "Fundamentos"),
]

# Solo se cargan recursos propios y las fuentes de Google Fonts.
POLITICA_CONTENIDO = (
    "default-src 'self'; "
    "style-src 'self' https://fonts.googleapis.com; "
    "font-src https://fonts.gstatic.com; "
    "img-src 'self' data:; "
    "script-src 'self'; "
    "base-uri 'self'; form-action 'self'; frame-ancestors 'none'"
)


def create_app() -> Flask:
    app = Flask(__name__)
    # Las imágenes y el CSS se guardan en la caché del navegador por un día.
    app.config["SEND_FILE_MAX_AGE_DEFAULT"] = int(os.environ.get("CACHE_ESTATICOS", 86400))

    @app.context_processor
    def comunes():
        return {"paginas": PAGINAS}

    @app.get("/")
    def ecosistema():
        return render_template("ecosistema.html")

    # Con la barra final, al congelar el sitio (freeze.py) cada página queda en <página>/index.html,
    # que GitHub Pages sirve como HTML. Flask redirige solo /android a /android/.
    @app.get("/android/")
    def android():
        return render_template("android.html")

    @app.get("/escritorio/")
    def escritorio():
        return render_template("escritorio.html")

    @app.get("/hemeroteca/")
    def hemeroteca():
        return render_template("hemeroteca.html")

    @app.get("/fundamentos/")
    def fundamentos():
        return render_template("fundamentos.html")

    @app.get("/salud")
    def salud():
        return jsonify(estado="ok")

    @app.errorhandler(404)
    def no_encontrada(_error):
        return render_template("404.html"), 404

    @app.after_request
    def cabeceras(respuesta):
        respuesta.headers.setdefault("Content-Security-Policy", POLITICA_CONTENIDO)
        respuesta.headers.setdefault("X-Content-Type-Options", "nosniff")
        respuesta.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        return respuesta

    return app
