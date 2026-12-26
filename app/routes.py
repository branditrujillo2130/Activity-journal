from flask import Blueprint, request, jsonify, g
from app.extensions import db
from app.models import Activity, Child
from app.services.auth_services import token_required

activities_bp = Blueprint("activities", __name__)

def validate_activity(data):
    for field in ["min_age", "max_age"]:
        if field in data and data[field] is not None:
            if not isinstance(data[field], (int, float)) or data[field] < 0:
                return f"{field} must be a non-negative number"

    if "location" in data:
        if data["location"] not in ["inside", "outside", None]:
            return "location must be inside or outside"

    if "noise_level" in data:
        if data["noise_level"] not in ["quiet", "loud", None]:
            return "noise_level must be quiet or loud"

    if "duration" in data:
        if data["duration"] not in ["quick", "longer", None]:
            return "duration must be quick or longer"

    return None

@activities_bp.route("/health", methods=["GET"])
def health():
    return {"status": "ok"}, 200

@activities_bp.post("/activities")
@token_required
def create_activity():
    data = request.get_json(silent=True) or {}
    
    error = validate_activity(data)
    if error:
        return jsonify({"error": error}), 400

    min_age = data.get("min_age")
    max_age = data.get("max_age")

    if min_age is not None and max_age is not None:
        if min_age > max_age:
            return jsonify({"error": "min_age cannot exceed max_age"}), 400


    if not data.get("title"):
        return jsonify({"error": "title is required"}), 400

    child_id = data.get("child_id")

    if child_id is not None:
        child = db.session.get(Child, child_id)

        if not child:
            return jsonify({"error": "Child not found"}), 404

        if child.user_id != g.user_id:
            return jsonify({"error": "Forbidden"}), 403

    new_activity = Activity(
        title=data["title"],
        description=data.get("description"),
        user_id=g.user_id,
        child_id=child_id,
        min_age=data.get("min_age"),
        max_age=data.get("max_age"),
        location=data.get("location"),
        noise_level=data.get("noise_level"),
        duration=data.get("duration"),
        completed=False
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
                "child_id": new_activity.child_id,
                "min_age": new_activity.min_age,
                "max_age": new_activity.max_age,
                "location": new_activity.location,
                "noise_level": new_activity.noise_level,
                "duration": new_activity.duration,
                "completed": new_activity.completed,
            }
        ),
        201,
    )

@activities_bp.get("/activities")
@token_required
def get_activities():
    query = Activity.query.filter_by(user_id=g.user_id)

    child_id = request.args.get("child_id", type=int)
    age = request.args.get("age", type=float)
    location = request.args.get("location")
    noise_level = request.args.get("noise_level")
    duration = request.args.get("duration")

    if child_id is not None:
        query = query.filter_by(child_id=child_id)

    if age is not None:
        query = query.filter(
            Activity.min_age <= age,
            Activity.max_age >= age
        )

    if location:
        query = query.filter_by(location=location)

    if noise_level:
        query = query.filter_by(noise_level=noise_level)

    if duration:
        query = query.filter_by(duration=duration)

    activities = query.all()

    return jsonify([
        {
            "id": activity.id,
            "title": activity.title,
            "description": activity.description,
            "user_id": activity.user_id,
            "child_id": activity.child_id,
            "min_age": activity.min_age,
            "max_age": activity.max_age,
            "location": activity.location,
            "noise_level": activity.noise_level,
            "duration": activity.duration,
            "completed": activity.completed,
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
        "child_id": activity.child_id,
        "min_age": activity.min_age,
        "max_age": activity.max_age,
        "location": activity.location,
        "noise_level": activity.noise_level,
        "duration": activity.duration,
        "completed": activity.completed,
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

    error = validate_activity(data)
    if error:
        return jsonify({"error": error}), 400
    
    min_age = data.get("min_age", activity.min_age)
    max_age = data.get("max_age", activity.max_age)
    
    if min_age is not None and max_age is not None:
        if min_age > max_age:
            return jsonify({"error": "min_age cannot exceed max_age"}), 400

    if "title" in data:
        if not data["title"]:
            return jsonify({"error": "title is required"}), 400
        activity.title = data["title"]

    if "description" in data:
        activity.description = data["description"]

    if "child_id" in data:
        child_id = data["child_id"]

        if child_id is not None:
            child = db.session.get(Child, child_id)

            if not child:
                return jsonify({"error": "Child not found"}), 404

            if child.user_id != g.user_id:
                return jsonify({"error": "Forbidden"}), 403

        activity.child_id = child_id

    if "min_age" in data:
        activity.min_age = data["min_age"]

    if "max_age" in data:
        activity.max_age = data["max_age"]

    if "location" in data:
        activity.location = data["location"]

    if "noise_level" in data:
        activity.noise_level = data["noise_level"]

    if "duration" in data:
        activity.duration = data["duration"]

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return jsonify({"error": "completed must be true or false"}), 400
        activity.completed = data["completed"]

    db.session.commit()

    return jsonify({
        "id": activity.id,
        "title": activity.title,
        "description": activity.description,
        "user_id": activity.user_id,
        "child_id": activity.child_id,
        "min_age": activity.min_age,
        "max_age": activity.max_age,
        "location": activity.location,
        "noise_level": activity.noise_level,
        "duration": activity.duration,
        "completed": activity.completed,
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

