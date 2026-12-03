from flask import Blueprint, current_app, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from backend.extensions import db
from backend.models import User
from backend.decorators import login_required
auth = Blueprint("auth", __name__)


DEMO_ACCOUNTS = {"faculty": "faculty@demo.invalid", "admin": "admin@demo.invalid"}


def local_demo_available():
    return current_app.config.get("LOCAL_DEMO") and request.remote_addr in ("127.0.0.1", "::1")


@auth.get("/demo")
def demo_status():
    return jsonify({"enabled": bool(local_demo_available())})


@auth.post("/demo")
def demo_login():
    if not local_demo_available():
        return jsonify({"message": "Demo sign-in is only available in local demo mode."}), 404
    data = request.get_json(silent=True)
    role = data.get("role") if isinstance(data, dict) else None
    if role not in ("faculty", "admin"):
        return jsonify({"message": "Choose the faculty or administrator demo."}), 400
    user = User.query.filter_by(email=DEMO_ACCOUNTS[role], role=role).first()
    if not user:
        return jsonify({"message": "Start FacultyHub with python -m backend.demo first."}), 503
    session.clear()
    session.update(user_id=user.id, role=user.role)
    return jsonify({"role": user.role})


@auth.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"message": "All fields are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"message": "Email already registered"}), 409

    new_user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
        role="faculty"
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({"message": "User registered successfully"}), 201


@auth.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    email = data.get("email")
    password = data.get("password")

    if not email or not password:
        return jsonify({"message": "Email and password required"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"message": "Invalid email or password"}), 401
    session.clear()
    session["user_id"] = user.id
    session["role"] = user.role
    return jsonify({
        "message": "Login successful",
        "user": {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
    }), 200
@auth.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out successfully"}), 200


@auth.route("/me", methods=["GET"])
@login_required
def me():
    user = User.query.get(session["user_id"])
    return jsonify({
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "department": user.department
    }), 200