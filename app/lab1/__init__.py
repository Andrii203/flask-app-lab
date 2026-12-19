from flask import Blueprint

lab1_bp = Blueprint("lab1", __name__)


@lab1_bp.route("/")
def main():
    return "Hello, world!"
