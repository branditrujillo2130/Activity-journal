from dotenv import load_dotenv

load_dotenv()

from flask import Flask
from app.extensions import db, migrate
from app.config import config


def create_app(config_name="development"):
    app = Flask(__name__)

    app.config.from_object(config[config_name])


def create_app(config_name="development"):
    app = Flask(__name__)

    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

    from app.routes import activities_bp
    app.register_blueprint(activities_bp)

    return app