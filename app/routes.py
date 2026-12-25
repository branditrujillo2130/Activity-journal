from flask import Blueprint, request, jsonify, g
from app.extensions import db
from app.models import Activity
from app.services.auth_services import token_required

activities_bp = Blueprint("activities", __name__)

@activities_bp.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

@activities_bp.post("/activities")
@token_required
def create_activity():
    data = request.get_json(silent=True) or {}

    if not data.get("title"):
        return jsonify({"error": "title is required"}), 400

    new_activity = Activity(
        title=data["title"],
        description=data.get("description"),
        user_id=g.user_id
    )

    db.session.add(new_activity)
    db.session.commit()

    return (
        jsonify(
            {
                "id": new_activity.id,
                "title": new_activity.title,
                "description": new_activity.description,
                "user_id": new_activity.user_id,
            }
        ),
        201,
    )

@activities_bp.get("/activities")
@token_required
def get_activities():
    activities = Activity.query.filter_by(user_id=g.user_id).all()

    return jsonify([
        {
            "id": activity.id,
            "title": activity.title,
            "description": activity.description,
            "user_id": activity.user_id,
        }
        for activity in activities
    ]), 200

@activities_bp.get("/activities/<int:activity_id>")
@token_required
def get_activity(activity_id):
    activity = db.session.get(Activity, activity_id)

    if not activity:
        return jsonify({"error": "Activity not found"}), 404

    if activity.user_id != g.user_id:
        return jsonify({"error": "Forbidden"}), 403

    return jsonify({
        "id": activity.id,
        "title": activity.title,
        "description": activity.description,
        "user_id": activity.user_id,
    }), 200

@activities_bp.patch("/activities/<int:activity_id>")
@token_required
def update_activity(activity_id):
    activity = db.session.get(Activity, activity_id)

    if not activity:
        return jsonify({"error": "Activity not found"}), 404

    if activity.user_id != g.user_id:
        return jsonify({"error": "Forbidden"}), 403

    data = request.get_json(silent=True) or {}

    if "title" in data:
        if not data["title"]:
            return jsonify({"error": "title is required"}), 400
        activity.title = data["title"]

    if "description" in data:
        activity.description = data["description"]

    db.session.commit()

    return jsonify({
        "id": activity.id,
        "title": activity.title,
        "description": activity.description,
        "user_id": activity.user_id,
    }), 200

@activities_bp.delete("/activities/<int:activity_id>")
@token_required
def delete_activity(activity_id):
    activity = db.session.get(Activity, activity_id)

    if not activity:
        return jsonify({"error": "Activity not found"}), 404

    if activity.user_id != g.user_id:
        return jsonify({"error": "Forbidden"}), 403

    db.session.delete(activity)
    db.session.commit()

    return jsonify({"message": "Activity deleted successfully"}), 200