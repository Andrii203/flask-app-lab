from flask import Blueprint

user_bp = Blueprint("users", __name__, url_prefix="/users", template_folder="templates")

from . import models, views  # noqa: E402,F401
