import os
from datetime import datetime

from flask import current_app
from tinydb import TinyDB

SEED_PRODUCTS = [
    {"name": "Laptop", "price": 1200.0, "category": "laptops", "quantity": 5, "image": None,
     "content": "Потужний ноутбук з процесором Intel Core i7, 16 ГБ оперативної пам’яті та SSD на 512 ГБ."},
    {"name": "Phone", "price": 800.0, "category": "phones", "quantity": 12, "image": None,
     "content": "Смартфон із 6.5-дюймовим OLED-дисплеєм, подвійною камерою та акумулятором на 5000 мА·год."},
    {"name": "PC", "price": 1800.0, "category": "pcs", "quantity": 3, "image": None,
     "content": "Настільний комп’ютер для ігор або роботи з графікою: RTX 4070, 32 ГБ RAM, 1 ТБ SSD."},
]


def get_table():
    path = current_app.config["PRODUCTS_DB"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    db = TinyDB(path, ensure_ascii=False, indent=2, encoding="utf-8")
    table = db.table("products")
    if not db.storage.read() or "products" not in (db.storage.read() or {}):
        now = datetime.now().isoformat(timespec="seconds")
        table.insert_multiple([dict(p, created_at=now) for p in SEED_PRODUCTS])
    return db, table


def all_products():
    db, table = get_table()
    try:
        return [dict(doc, id=doc.doc_id) for doc in table.all()]
    finally:
        db.close()


def get_product(product_id):
    db, table = get_table()
    try:
        doc = table.get(doc_id=product_id)
        return dict(doc, id=doc.doc_id) if doc else None
    finally:
        db.close()


def add_product(data):
    db, table = get_table()
    try:
        data = dict(data, created_at=datetime.now().isoformat(timespec="seconds"))
        return table.insert(data)
    finally:
        db.close()


def update_product(product_id, data):
    db, table = get_table()
    try:
        data = {k: v for k, v in data.items() if k not in ("id", "created_at")}
        table.update(data, doc_ids=[product_id])
    finally:
        db.close()


def delete_product(product_id):
    db, table = get_table()
    try:
        table.remove(doc_ids=[product_id])
    finally:
        db.close()
