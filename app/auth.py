from flask import Blueprint, request, jsonify, g
from app.extensions import db
from app.models import User
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError
from app.services.auth_services import login_service, token_required
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"error": "Invalid JSON"}, 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not all(isinstance(value, str) and value.strip()
               for value in (username, email, password)):
        return {"error": "Username, email and password are required"}, 400

    new_user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password)
    )

    try:
        db.session.add(new_user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return {"error": "Username or email already exists"}, 409

    return {"message": "User registered successfully"}, 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    result, status_code = login_service(username, password)
    return jsonify(result), status_code

@auth_bp.get("/profile")
@token_required
def profile():
    user = db.session.get(User, g.user_id)

    if not user:
        return jsonify({"error": "User not found"}), 404

    return (
        jsonify(
            {
                "id": user.id,
                "username": user.username,
                "email": user.email,
            }
        ),
        200,
    )