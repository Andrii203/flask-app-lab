import os

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL")  # якщо не задано — instance/data.sqlite
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Журналювання SQL-запитів (лабораторна №8, п.13): SQLALCHEMY_ECHO=1 flask shell
    SQLALCHEMY_ECHO = os.environ.get("SQLALCHEMY_ECHO") == "1"
    PRODUCTS_DB = os.path.join(BASE_DIR, "data", "products.json")
    CONTACT_LOG = os.path.join(BASE_DIR, "logs", "contacts.log")
    MAX_CONTENT_LENGTH = 2 * 1024 * 1024


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    BCRYPT_LOG_ROUNDS = 4  # швидше хешування у тестах


class ProductionConfig(Config):
    DEBUG = False


config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
