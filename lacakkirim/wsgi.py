"""Titik masuk untuk server produksi (gunicorn): gunicorn wsgi:app"""
from werkzeug.middleware.proxy_fix import ProxyFix

from app import create_app

app = create_app()
# hosting (Render, Railway, dll.) berada di belakang proxy HTTPS: percayai header X-Forwarded-*
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
