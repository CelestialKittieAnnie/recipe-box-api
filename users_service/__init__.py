from flask import Flask

from users_service.config import UsersConfig
from users_service.extensions import db, migrate
from users_service import models  # noqa: F401


def create_app():
    app = Flask(__name__)
    app.config.from_object(UsersConfig)

    db.init_app(app)
    migrate.init_app(app, db, directory="users_service/migrations")

    from users_service.routes import users_bp

    app.register_blueprint(users_bp)
    return app
