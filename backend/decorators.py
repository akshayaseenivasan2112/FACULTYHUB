from functools import wraps
from flask import session, jsonify


def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return jsonify({"message": "Please login first"}), 401
        return f(*args, **kwargs)
    return wrapper


def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return jsonify({"message": "Please login first"}), 401
            if session.get("role") not in roles:
                return jsonify({"message": "Access denied"}), 403
            return f(*args, **kwargs)
        return wrapper
    return decorator