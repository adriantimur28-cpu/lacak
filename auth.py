"""Dekorator kontrol akses berbasis peran."""
from functools import wraps

from flask import abort, redirect, request, session, url_for


def login_required(*peran_diizinkan):
    """Wajib login; bila peran diberikan, hanya peran tersebut yang boleh masuk."""
    def deko(fn):
        @wraps(fn)
        def bungkus(*a, **kw):
            if "uid" not in session:
                return redirect(url_for("auth.login", next=request.path))
            if peran_diizinkan and session.get("peran") not in peran_diizinkan:
                abort(403)
            return fn(*a, **kw)
        return bungkus
    return deko
