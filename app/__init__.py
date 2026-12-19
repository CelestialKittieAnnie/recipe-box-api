import os

from dotenv import load_dotenv
from flask import Flask, jsonify

from app.config import CONFIG_MAP
from app.db import close_db, init_db

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]


def create_app(config_name: str = "development"):
    if config_name not in CONFIG_MAP:
        raise ValueError(f"Unknown config_name: {config_name}")

    app = Flask(__name__)
    app.config.from_object(CONFIG_MAP[config_name])

    init_db(app)
    app.teardown_appcontext(close_db)

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    from app.routes.auth import auth_bp
    from app.routes.recipes import recipes_bp

    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="")

    return app
