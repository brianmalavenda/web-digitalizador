# Web del proyecto Digitalizador

Sitio informativo del ecosistema de digitalización de prensa en papel. Tiene cuatro páginas:

| Ruta | Página |
|---|---|
| `/` | **Ecosistema**: cómo trabajan juntas Captura Andes (Android), Nube Andes, la app de escritorio, la base de conocimiento y la Hemeroteca web |
| `/android` | **App Android**: guía paso a paso de Captura Andes (sesión, carátula, grilla, carpetas automáticas y sincronización con la nube) |
| `/escritorio` | **App de escritorio**: guía del Digitalizador de textos en papel |
| `/hemeroteca` | **Hemeroteca web**: qué es, cómo se usa (con capturas) y cómo se conecta con la app de escritorio |
| `/fundamentos` | **Fundamentos**: la fundamentación del proyecto |

Hecha con Flask y plantillas Jinja, sin base de datos: todo el contenido es fijo y está en las plantillas.

## Levantarla con Docker

```bash
cp .env.example .env          # opcional: cambiar el puerto (por defecto 8080)
docker compose up -d --build
# http://localhost:8080
```

Un solo contenedor (`web-proyecto-digitalizador`) con gunicorn y dos procesos. Se reinicia solo si el
servidor arranca de nuevo (`restart: unless-stopped`) y Docker lo revisa cada 30 segundos en `/salud`.

```bash
docker compose ps             # estado y "healthy"
docker compose logs -f web    # registro de visitas
docker compose up -d --build  # después de cambiar algo
docker compose down           # apagarla
```

El puerto 8000 ya lo usa la Hemeroteca web: por eso esta usa el 8080.

## Desarrollo sin Docker

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/flask --app wsgi run --debug --port 8080   # recarga sola al guardar
.venv/bin/pytest                                     # tests
```

## Estructura

```
app/
  __init__.py          rutas de las páginas, /salud, página 404 y cabeceras de seguridad
  templates/
    base.html          encabezado con las solapas y pie, comunes a todas las páginas
    ecosistema.html    una plantilla por página
    android.html
    escritorio.html
    hemeroteca.html
    fundamentos.html
    404.html
  static/
    css/sitio.css      todo el diseño (tema claro y oscuro según el sistema)
    js/sitio.js        etiqueta las celdas de las tablas para leerlas apiladas en el celular
    img/capturas/      capturas de la Hemeroteca web
    img/icono.png      ícono de la pestaña (provisorio, el de la hemeroteca)
tests/
wsgi.py                punto de entrada de gunicorn
```

## Cambiar el contenido

- **Texto de una página:** se edita su plantilla en `app/templates/`. Los enlaces a otra página se escriben
  con `{{ url_for('hemeroteca') }}` (o `ecosistema`, `android`, `escritorio`, `fundamentos`), no con la ruta a mano.
- **Una página nueva:** una plantilla que extienda `base.html`, una ruta en `app/__init__.py` y su solapa
  en la lista `PAGINAS` del mismo archivo.
- **Capturas de la hemeroteca:** reemplazar los `.webp` de `app/static/img/capturas/` con el mismo nombre.
  Las cifras de la página (ediciones, años, cobertura) son las del 10/12/2026 y están escritas en
  `hemeroteca.html`: hay que actualizarlas a mano junto con las capturas.

La web no usa estilos ni scripts en línea: la cabecera `Content-Security-Policy` solo permite los archivos
propios y Google Fonts. Para dar estilo a algo nuevo, agregar una clase en `sitio.css` en lugar de
`style="..."`.

## Publicarla en GitHub Pages

GitHub Pages no ejecuta Python, así que la web se "congela" con Frozen-Flask: `freeze.py` visita cada
página y guarda el HTML en `build/` junto con `static/` y un `404.html`.

```bash
.venv/bin/python freeze.py                                    # genera build/
.venv/bin/python -m http.server -d build 8081                 # para mirarla (con FREEZER_BASE_URL=http://localhost:8081/)
```

El workflow `.github/workflows/pages.yml` hace esto solo en cada push a `main`: corre los tests, congela
la web y la publica en https://brianmalavenda.github.io/web-digitalizador/. Hay que activarlo una vez en
**Settings → Pages → Build and deployment → Source: GitHub Actions**.

En GitHub Pages no se pueden mandar cabeceras propias, así que la `Content-Security-Policy` y las otras
cabeceras de seguridad solo están en la versión con Docker.

## Publicarla en un servidor propio

Detrás del proxy del servidor (Nginx, Caddy, Traefik…) apuntando a `http://localhost:8080`, que es quien
pone el HTTPS. La web no guarda datos ni tiene formularios, así que no necesita nada más.
