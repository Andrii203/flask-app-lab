"""Insert data into products table

Revision ID: 916e13dcbdad
Revises: fff7e0f081f6
Create Date: 2026-12-19 21:33:10.359390

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import table, column


# revision identifiers, used by Alembic.
revision = '916e13dcbdad'
down_revision = 'fff7e0f081f6'
branch_labels = None
depends_on = None


def upgrade():
    # Таблиці описуємо "легкими" об'єктами table()/column(), щоб міграція не залежала від моделей
    categories_table = table(
        'categories',
        column('id', sa.Integer),
        column('name', sa.String),
    )
    products_table = table(
        'products',
        column('name', sa.String),
        column('price', sa.Float),
        column('active', sa.Boolean),
        column('category_id', sa.Integer),
    )

    # --- Вставка категорій ---
    op.bulk_insert(categories_table, [
        {'name': 'Electronics'},
        {'name': 'Books'},
        {'name': 'Clothing'},
    ])

    # --- Вставка продуктів ---
    op.bulk_insert(products_table, [
        {'name': 'Laptop', 'price': 1200.0, 'active': True, 'category_id': 1},
        {'name': 'Smartphone', 'price': 800.0, 'active': True, 'category_id': 1},
        {'name': 'Novel', 'price': 20.0, 'active': True, 'category_id': 2},
        {'name': 'T-Shirt', 'price': 25.0, 'active': False, 'category_id': 3},
    ])


def downgrade():
    # Видаляємо тільки ці вставлені продукти та категорії
    op.execute("""
        DELETE FROM products
        WHERE name IN ('Laptop', 'Smartphone', 'Novel', 'T-Shirt');
    """)
    op.execute("""
        DELETE FROM categories
        WHERE name IN ('Electronics', 'Books', 'Clothing');
    """)
