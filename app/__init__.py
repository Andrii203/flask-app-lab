import os

from flask import Flask, render_template
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from .config import config


# Єдиний стиль іменування обмежень (рекомендація Flask-SQLAlchemy / Alembic)
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


db = SQLAlchemy(model_class=Base)
migrate = Migrate()
bcrypt = Bcrypt()
login_manager = LoginManager()
# Налаштування переспрямування неавторизованих користувачів
login_manager.login_view = "users.login"
login_manager.login_message = "Будь ласка, увійдіть, щоб відкрити цю сторінку."
login_manager.login_message_category = "warning"


def create_app(config_name=None):
    """Application factory: створює застосунок для режиму development / testing / production."""
    config_name = config_name or os.environ.get("FLASK_CONFIG", "default")
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    os.makedirs(app.instance_path, exist_ok=True)
    if not app.config.get("SQLALCHEMY_DATABASE_URI"):
        app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(app.instance_path, "data.sqlite")

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    login_manager.init_app(app)

    from . import views
    views.register(app)

    from .lab1 import lab1_bp
    from .lab2 import lab2_bp
    from .users import user_bp
    from .products import products_bp
    from .posts import post_bp

    app.register_blueprint(lab1_bp, url_prefix="/lab1")
    app.register_blueprint(lab2_bp, url_prefix="/lab2")
    app.register_blueprint(user_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(post_bp)

    @app.errorhandler(404)
    def page_not_found(error):
        return render_template("404.html"), 404

    return app
