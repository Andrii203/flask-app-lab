#!/usr/bin/env bash
# Відтворення ходу лабораторної №7 «Зв'язки. Міграції» у чистій копії проєкту.
# Запускається у GitHub Actions (job lab7-migrations). Результат — нові файли міграцій у $DEMO/migrations/versions.
set -eu
SRC=$(pwd)
DEMO=/tmp/lab7demo
rm -rf "$DEMO" && cp -r "$SRC" "$DEMO" && cd "$DEMO"
rm -rf instance
export FINAL_MODELS=/tmp/lab7_final_models.py
cp app/products/models.py "$FINAL_MODELS"
# залишаємо тільки міграції попередньої роботи (posts)
find migrations/versions -name '*.py' ! -name 'dd928d38d15a_*' ! -name '4d1e8ba890e2_*' -delete

stage() { python scripts/lab7/model_stage.py "$@"; }
latest() { ls -t migrations/versions/*.py | head -1; }
step() { echo; echo "==================== $* ===================="; }
sql() { python - "$@" <<'PY'
import sqlite3, sys
c = sqlite3.connect("instance/data.sqlite")
for q in sys.argv[1:]:
    cur = c.execute(q)
    names = [d[0] for d in cur.description] if cur.description else []
    rows = cur.fetchall()
    print("sqlite>", q)
    if names:
        print(" | ".join(names))
    for r in rows:
        print(" | ".join("NULL" if v is None else str(v) for v in r))
PY
}

step "Початковий стан: міграції попередньої роботи"
flask db upgrade

step "Частина 1. Модель Product: flask db migrate -m 'Add Product' / upgrade"
stage 1 --naming off
flask db migrate -m "Add Product"
flask db upgrade
flask shell <<'PY'
from app import db
from app.products.models import Product
p1 = Product(name="Pc", price=700)
p2 = Product(name="MAC", price=500)
db.session.add_all([p1, p2])
db.session.commit()
from sqlalchemy import select
stmt = select(Product)
products = db.session.execute(stmt).scalars().all()
products
PY
sql "SELECT * FROM products"

step "Частина 2. Модель Category і зв'язок One-to-Many (без naming_convention)"
stage 2 --naming off
flask db migrate -m "Add category"
F=$(latest)
echo "--- $F (ім'я зовнішнього ключа = None):"
grep -n "foreign_key\|drop_constraint" "$F"
echo ">>> Обмеження без імені не можна створити/видалити у batch-режимі SQLite -> задаємо ім'я вручну"
sed -i "s/create_foreign_key(None,/create_foreign_key('fk_category_id',/; s/drop_constraint(None,/drop_constraint('fk_category_id',/" "$F"
grep -n "foreign_key\|drop_constraint" "$F"
flask db upgrade
step "flask db downgrade (відкат) і видалення цієї міграції"
flask db downgrade
rm "$F"
flask db current

step "Частина 3. naming_convention у класі Base -> повторна міграція"
stage 2 --naming on
flask db migrate -m "Add category"
grep -n "foreign_key\|unique\|drop_constraint" "$(latest)"
flask db upgrade
flask db check

step "Частина 4. Поле active (NOT NULL без server_default)"
stage 3 --naming on
flask db check || echo ">>> Очікувано: модель і схема БД відрізняються"
flask db migrate -m "Add active to products"
F=$(latest)
flask db upgrade || echo ">>> Очікувана помилка: Cannot add a NOT NULL column with default value NULL"
echo ">>> Спосіб 3: додаємо server_default=sa.true() (у модель і у файл міграції)"
stage 4 --naming on
sed -i "s/sa.Column('active', sa.Boolean(), nullable=False)/sa.Column('active', sa.Boolean(), nullable=False, server_default=sa.true())/" "$F"
grep -n "active" "$F"
flask db current
flask db heads
flask db upgrade
flask db check
sql "SELECT id, name, price, category_id, active FROM products"

step "Частина 5. Заповнення даними (flask shell)"
flask shell <<'PY'
from app import db
from app.products.models import Product, Category
iphone = Product(name="iPhone 15", price=999.99)
db.session.add(iphone)
db.session.commit()
laptops = Category(name="Laptops")
db.session.add(laptops)
product = Product(name="Gaming Laptop", price=1500.00, active=False, category=laptops)
db.session.add(product)
db.session.commit()
product.category.name
laptops.products
PY

step "Частина 6. Поле created_at (default=datetime.utcnow)"
stage 5 --naming on
flask db migrate -m "Add created_at"
F=$(latest)
flask db upgrade || echo ">>> Очікувана помилка: Cannot add a NOT NULL column with default value NULL"
sed -i 's/sa.Column(.created_at., sa.DateTime(timezone=True), nullable=False)/sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"))/' "$F"
grep -n "created_at" "$F"
flask db upgrade
sql "SELECT * FROM products"
step "Відкат, видалення міграції та server_default=func.now() у моделі"
flask db downgrade
rm "$F"
stage final --naming on
flask db migrate -m "Add created_at with server_default"
grep -n "created_at" "$(latest)"
flask db upgrade
flask db check

step "Частина 7. Міграція вручну для додавання даних"
flask db migrate -m "nothing" || true
flask db revision -m "Insert data into products table"
python scripts/lab7/insert_data_migration.py "$(latest)"
flask db upgrade
flask db check

step "ПІДСУМОК: схема таблиць"
sql "SELECT name, sql FROM sqlite_master WHERE type='table' AND name IN ('categories', 'products')"
step "ПІДСУМОК: дані у БД"
sql "SELECT * FROM categories" "SELECT * FROM products" "SELECT * FROM alembic_version"
step "ПІДСУМОК: flask db history"
flask db history
flask db current
