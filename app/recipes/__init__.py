from flask import Blueprint

recipes_bp = Blueprint("recipes", __name__)

from app.recipes import routes  # noqa: E402, F401
