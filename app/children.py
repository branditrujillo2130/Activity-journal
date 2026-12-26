from flask import Blueprint, request, jsonify, g
from app.extensions import db
from app.models import Child, Activity
from app.services.auth_services import token_required

children_bp = Blueprint("children", __name__, url_prefix="/children")

@children_bp.route("", methods=["POST"])
@token_required
def create_child():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    age = data.get("age")

    if not name or age is None:
        return jsonify({"error": "Name and age are required"}), 400

    if not isinstance(age, (int, float)) or age < 0:
        return jsonify({"error": "Age must be a non-negative number"}), 400

    child = Child(
        name=name,
        age=age,
        user_id=g.user_id
    )

    db.session.add(child)
    db.session.commit()

    return jsonify({
        "id": child.id,
        "name": child.name,
        "age": child.age,
        "user_id": child.user_id
    }), 201

@children_bp.route("", methods=["GET"])
@token_required
def get_children():
    children = Child.query.filter_by(user_id=g.user_id).all()

    return jsonify([
        {
            "id": child.id,
            "name": child.name,
            "age": child.age,
            "user_id": child.user_id
        }
        for child in children
    ]), 200

@children_bp.route("/<int:child_id>/progress", methods=["GET"])
@token_required
def get_progress(child_id):
    child = db.session.get(Child, child_id)

    if not child:
        return jsonify({"error": "Child not found"}), 404

    if child.user_id != g.user_id:
        return jsonify({"error": "Forbidden"}), 403

    total = Activity.query.filter_by(
        child_id=child_id,
        user_id=g.user_id
    ).count()

    completed = Activity.query.filter_by(
        child_id=child_id,
        user_id=g.user_id,
        completed=True
    ).count()

    return jsonify({
        "child_id": child.id,
        "total_activities": total,
        "completed_activities": completed,
        "remaining_activities": total - completed
    }), 200

@children_bp.route("/<int:child_id>/suggestions", methods=["GET"])
@token_required
def get_suggestions(child_id):
    child = db.session.get(Child, child_id)

    if not child:
        return jsonify({"error": "Child not found"}), 404

    if child.user_id != g.user_id:
        return jsonify({"error": "Forbidden"}), 403

    if child.age < 1:
        suggestions = ["Tummy time", "Peekaboo", "Sensory play"]
    elif child.age < 3:
        suggestions = ["Color matching", "Animal sounds", "Shape sorting"]
    elif child.age < 6:
        suggestions = ["Alphabet practice", "Counting games", "Finger painting"]
    elif child.age < 12:
        suggestions = ["Science experiments", "Reading challenge", "Drawing"]
    else:
        suggestions = ["Creative writing", "Cooking practice", "Learning a new skill"]

    return jsonify({
        "child_id": child.id,
        "age": child.age,
        "suggestions": suggestions
    }), 200