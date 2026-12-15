import pytest

from app import PAGINAS, create_app

RUTAS = {"ecosistema": "/", "android": "/android/", "escritorio": "/escritorio/", "hemeroteca": "/hemeroteca/", "fundamentos": "/fundamentos/"}


@pytest.mark.parametrize("ruta", ["/android", "/escritorio", "/hemeroteca", "/fundamentos"])
def test_las_rutas_sin_barra_final_redirigen(cliente, ruta):
    r = cliente.get(ruta)
    assert r.status_code == 308
    assert r.headers["Location"].endswith(ruta + "/")


@pytest.fixture
def cliente():
    return create_app().test_client()


@pytest.mark.parametrize("nombre,ruta", RUTAS.items())
def test_cada_pagina_responde_y_marca_su_solapa(cliente, nombre, ruta):
    r = cliente.get(ruta)
    assert r.status_code == 200
    html = r.get_data(as_text=True)
    etiqueta = dict(PAGINAS)[nombre]
    assert f'aria-current="page">{etiqueta}</a>' in html
    assert html.count('aria-current="page"') == 1


def test_los_enlaces_entre_paginas_no_usan_almohadilla(cliente):
    for ruta in RUTAS.values():
        html = cliente.get(ruta).get_data(as_text=True)
        for nombre in RUTAS:
            assert f'href="#{nombre}"' not in html


def test_las_capturas_de_la_hemeroteca_existen(cliente):
    html = cliente.get("/hemeroteca/").get_data(as_text=True)
    for captura in ("catalogo", "existencias", "comparar", "cobertura"):
        url = f"/static/img/capturas/{captura}.webp"
        assert url in html
        assert cliente.get(url).status_code == 200


def test_estaticos(cliente):
    assert cliente.get("/static/css/sitio.css").status_code == 200
    assert cliente.get("/static/js/sitio.js").status_code == 200


def test_salud(cliente):
    assert cliente.get("/salud").get_json() == {"estado": "ok"}


def test_pagina_inexistente(cliente):
    r = cliente.get("/no-existe")
    assert r.status_code == 404
    assert "Esta página no existe" in r.get_data(as_text=True)


def test_cabeceras_de_seguridad(cliente):
    r = cliente.get("/")
    assert "fonts.googleapis.com" in r.headers["Content-Security-Policy"]
    assert r.headers["X-Content-Type-Options"] == "nosniff"


def test_las_capturas_de_la_app_android_existen(cliente):
    import re
    html = cliente.get("/android/").get_data(as_text=True)
    urls = set(re.findall(r'src="(/static/img/android/[^"]+)"', html))
    assert len(urls) >= 12
    for url in urls:
        assert cliente.get(url).status_code == 200, url
