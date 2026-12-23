from flask import Blueprint

activities_bp = Blueprint("activities", __name__)

@activities_bp.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200