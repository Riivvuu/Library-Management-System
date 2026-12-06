from flask import abort
from flask_login import current_user
from functools import wraps
from extension import login_manager


def search_conditions(q, *columns):
    conditions = []
    for col in columns:
        conditions.append(col.ilike(f"{q}%"))
    return conditions


def librarian_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if current_user.role != "librarian":
            abort(403)
        return f(*args, **kwargs)

    return wrapper


def member_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()
        if current_user.role != "member":
            abort(403)
        return f(*args, **kwargs)

    return wrapper
