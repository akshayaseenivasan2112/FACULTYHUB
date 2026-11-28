from getpass import getpass
from werkzeug.security import generate_password_hash
from backend.app import app
from backend.extensions import db
from backend.models import User

with app.app_context():
    db.create_all()

    username = input("Admin username: ")
    email = input("Admin email: ")
    password = getpass("Admin password: ")

    if User.query.filter_by(email=email).first():
        print("A user with this email already exists.")
    else:
        admin_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            role="admin",
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Admin account created successfully.")