from flask import Flask

app = Flask(__name__)
app.config.from_pyfile("../config.py")

from . import views  # noqa: E402,F401

from .lab1 import lab1_bp  # noqa: E402
from .lab2 import lab2_bp  # noqa: E402
from .users import user_bp  # noqa: E402
from .products import products_bp  # noqa: E402

app.register_blueprint(lab1_bp, url_prefix="/lab1")
app.register_blueprint(lab2_bp, url_prefix="/lab2")
app.register_blueprint(user_bp)
app.register_blueprint(products_bp)
