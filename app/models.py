from app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.Text, nullable=False)


class Activity(db.Model):
    __tablename__ = "activities"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    child_id = db.Column(
        db.Integer,
        db.ForeignKey("children.id", name="fk_activities_child_id"),
        nullable=True
    )
    min_age = db.Column(db.Float, nullable=True)
    max_age = db.Column(db.Float, nullable=True)
    location = db.Column(db.String(20), nullable=True)
    noise_level = db.Column(db.String(20), nullable=True)
    duration = db.Column(db.String(20), nullable=True)
    completed = db.Column(
        db.Boolean,
        default=False,
        server_default=db.false(),
        nullable=False
    )


class Child(db.Model):
    __tablename__ = "children"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    age = db.Column(db.Float, nullable=False)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )