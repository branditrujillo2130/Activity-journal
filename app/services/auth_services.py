import jwt
import datetime
from flask import current_app, request, jsonify, g
from app.models import User
from werkzeug.security import check_password_hash
from functools import wraps


def login_service(username, password):
    user = User.query.filter_by(username=username).first()

    if not user:
        return {"error": "Invalid username or password"}, 401

    if not check_password_hash(user.password_hash, password):
        return {"error": "Invalid username or password"}, 401

    user_id = user.id
    username = user.username

    lifetime_seconds = current_app.config["TOKEN_LIFETIME_SECONDS"]
    expiration = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=lifetime_seconds)

    payload = {
        "sub": str(user_id),
        "username": username,
        "exp": expiration,
    }

    secret = current_app.config["JWT_SECRET"]
    token = jwt.encode(payload, secret, algorithm="HS256")

    return {
        "id": user_id,
        "username": username,
        "token": token,
    }, 200

def token_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "missing or invalid Authorization header"}), 401

        token = auth_header[len("Bearer "):].strip()

        try:
            secret = current_app.config["JWT_SECRET"]
            decoded = jwt.decode(token, secret, algorithms=["HS256"])
            g.user_id = int(decoded["sub"])

        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token has expired, please log in again"}), 401

        except (jwt.PyJWTError, KeyError, ValueError, TypeError):
            return jsonify({"error": "invalid token"}), 401

        return f(*args, **kwargs)

    return wrapper