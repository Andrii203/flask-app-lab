import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")

# Lab 5: TinyDB, логування та завантаження файлів
PRODUCTS_DB = os.path.join(BASE_DIR, "data", "products.json")
CONTACT_LOG = os.path.join(BASE_DIR, "logs", "contacts.log")
MAX_CONTENT_LENGTH = 2 * 1024 * 1024  # 2 МБ на завантаження
