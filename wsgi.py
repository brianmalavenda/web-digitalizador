"""Punto de entrada para gunicorn (wsgi:app) y para `flask --app wsgi run`."""
from app import create_app

app = create_app()
