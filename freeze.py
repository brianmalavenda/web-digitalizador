"""Congela la web en HTML estático (carpeta build/) para publicarla en GitHub Pages.

    python freeze.py

FREEZER_BASE_URL dice dónde va a vivir el sitio, para que los enlaces lleven ese prefijo. Por defecto es
https://brianmalavenda.github.io/web-digitalizador/; el workflow de GitHub Actions le pasa la dirección
que devuelve GitHub Pages, así que también sirve si después se usa un dominio propio.
"""
import os
import warnings
from pathlib import Path

from flask import render_template
from flask_frozen import Freezer, MissingURLGeneratorWarning

from app import PAGINAS, create_app

BASE_URL = os.environ.get("FREEZER_BASE_URL", "https://brianmalavenda.github.io/web-digitalizador/")
DESTINO = Path(__file__).parent / "build"

app = create_app()
app.config.update(
    FREEZER_BASE_URL=BASE_URL,
    FREEZER_DESTINATION=str(DESTINO),
    FREEZER_REMOVE_EXTRA_FILES=True,
)

# Solo las páginas y /static: /salud es del contenedor Docker y no tiene sentido en un sitio estático.
freezer = Freezer(app, with_no_argument_rules=False, log_url_for=False)
warnings.filterwarnings("ignore", category=MissingURLGeneratorWarning)


@freezer.register_generator
def paginas():
    for endpoint, _nombre in PAGINAS:
        yield endpoint, {}


def congelar() -> None:
    urls = freezer.freeze()
    # GitHub Pages muestra build/404.html cuando no encuentra una dirección.
    with app.test_request_context("/404.html", base_url=BASE_URL):
        (DESTINO / "404.html").write_text(render_template("404.html"), encoding="utf-8")
    print(f"{len(urls)} archivos y 404.html en {DESTINO} (base {BASE_URL})")


if __name__ == "__main__":
    congelar()
