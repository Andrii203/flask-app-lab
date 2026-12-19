"""Seed authors and tags

Revision ID: 0d9e6c4a7f15
Revises: b5d40e7f2c93
Create Date: 2026-12-19 22:14:37.208664

"""
import secrets

from alembic import op
import sqlalchemy as sa
from werkzeug.security import generate_password_hash


# revision identifiers, used by Alembic.
revision = '0d9e6c4a7f15'
down_revision = 'b5d40e7f2c93'
branch_labels = None
depends_on = None

USERS = [('user1', 'user1@example.com'), ('user2', 'user2@example.com')]
TAGS = ['LifeStyle', 'Tech', 'Art', 'Science']


def upgrade():
    # Додаємо лише відсутні записи (міграцію можна безпечно застосовувати до БД з даними)
    conn = op.get_bind()
    users = sa.table('users', sa.column('username', sa.String), sa.column('email', sa.String),
                     sa.column('password', sa.String))
    tags = sa.table('tags', sa.column('name', sa.String))

    existing_users = {row[0] for row in conn.execute(sa.text('SELECT username FROM users'))}
    new_users = [
        # пароль випадковий: облікові записи-автори для демонстрації, без входу
        {'username': name, 'email': email, 'password': generate_password_hash(secrets.token_hex(16))}
        for name, email in USERS if name not in existing_users
    ]
    if new_users:
        op.bulk_insert(users, new_users)

    existing_tags = {row[0] for row in conn.execute(sa.text('SELECT name FROM tags'))}
    new_tags = [{'name': name} for name in TAGS if name not in existing_tags]
    if new_tags:
        op.bulk_insert(tags, new_tags)


def downgrade():
    op.execute("DELETE FROM post_tags WHERE tag_id IN (SELECT id FROM tags WHERE name IN ('LifeStyle', 'Tech', 'Art', 'Science'))")
    op.execute("DELETE FROM tags WHERE name IN ('LifeStyle', 'Tech', 'Art', 'Science')")
    op.execute("UPDATE posts SET user_id = NULL WHERE user_id IN (SELECT id FROM users WHERE username IN ('user1', 'user2'))")
    op.execute("DELETE FROM users WHERE username IN ('user1', 'user2')")
