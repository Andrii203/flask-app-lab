#!/usr/bin/env bash
# Відтворення ходу лабораторної №8 «ORM. Зв'язки між моделями» на чистій БД.
# Запускається у GitHub Actions (job lab8-relations).
set -eu
SRC=$(pwd)
DEMO=/tmp/lab8demo
rm -rf "$DEMO" && cp -r "$SRC" "$DEMO" && cd "$DEMO"
rm -rf instance
step() { echo; echo "==================== $* ===================="; }
columns() { python -c "import sqlite3,sys; c=sqlite3.connect('instance/data.sqlite'); [print(t, [r[1] for r in c.execute('pragma table_info(' + t + ')')]) for t in sys.argv[1:]]" "$@"; }

step "Стан БД після лабораторної №7"
flask db upgrade 916e13dcbdad
# декілька постів, створених до появи зв'язків (поле author ще існує)
python - <<'PY'
import sqlite3
c = sqlite3.connect("instance/data.sqlite")
c.executemany(
    "INSERT INTO posts (title, content, posted, category, is_active) VALUES (?, ?, datetime('now'), 'tech', 1)",
    [(t, f"Текст поста «{t}»") for t in ("Flask", "SQLAlchemy", "Jinja2")],
)
c.commit()
print(c.execute("SELECT id, title, author FROM posts").fetchall())
PY

step "П.1-2. Модель User і міграція: flask db upgrade (Add users table)"
flask db upgrade 7c1e5a9d3b20
columns users

step "П.3-4. Post.author -> Post.user_id + relationship: flask db upgrade"
flask db upgrade 3f8b2d6e9a41
columns posts

step "П.5-7. flask shell: користувачі, автори постів, пости користувачів"
flask shell <<'PY'
from app import db
from app.users.models import User
from app.posts.models import Post
u1 = User(username="andrii", email="andrii@example.com")
u1.set_password("andrii-pass")
u2 = User(username="olena", email="olena@example.com")
u2.set_password("olena-pass")
db.session.add_all([u1, u2])
db.session.commit()
db.session.scalars(db.select(User)).all()
# п.6: присвоюємо деяким постам автора - користувача з id=2
author = db.session.get(User, 2)
for post in db.session.scalars(db.select(Post).where(Post.id.in_([1, 3]))):
    post.user = author

db.session.commit()
# п.7: пости користувача з id=2 та з id=1
db.session.get(User, 2).posts
db.session.get(User, 1).posts
db.session.scalars(db.select(Post).where(Post.user_id == 2)).all()
PY

step "П.9. Tag + асоціативна таблиця post_tags: flask db upgrade"
flask db upgrade b5d40e7f2c93
columns tags post_tags

step "П.10. flask shell: теги, append(), теги поста, пости тегу"
flask shell <<'PY'
from app import db
from app.posts.models import Post, Tag
python, flask_tag, orm = Tag(name="Python"), Tag(name="Flask"), Tag(name="ORM")
db.session.add_all([python, flask_tag, orm])
p1, p2, p3 = (db.session.get(Post, i) for i in (1, 2, 3))
p1.tags.append(python)
p1.tags.append(flask_tag)
p2.tags.append(python)
p2.tags.append(orm)
p3.tags.append(python)
db.session.commit()
# усі теги деякого поста
p1.tags
# усі пости для деякого тегу
python.posts
db.session.scalars(db.select(Post).where(Post.tags.any(Tag.name == "ORM"))).all()
PY

step "Міграція з початковими даними (автори user1/user2 і теги для форми)"
flask db upgrade
flask db check
flask db history

step "П.13.1. Тестові дані: 5 дописів, 2 автори, 3 теги (без нових SELECT у вимірюванні)"
flask shell <<'PY'
from app import db
from app.posts.models import Post, Tag, post_tags
from app.users.models import User
db.session.execute(post_tags.delete())
for post in db.session.scalars(db.select(Post)).all():
    db.session.delete(post)

db.session.commit()
andrii = db.session.scalar(db.select(User).where(User.username == "andrii"))
olena = db.session.scalar(db.select(User).where(User.username == "olena"))
python = db.session.scalar(db.select(Tag).where(Tag.name == "Python"))
flask_tag = db.session.scalar(db.select(Tag).where(Tag.name == "Flask"))
orm = db.session.scalar(db.select(Tag).where(Tag.name == "ORM"))
data = [
    ("Вступ до Flask", andrii, [python, flask_tag, orm]),
    ("Моделі SQLAlchemy", olena, [orm, python]),
    ("Шаблони Jinja2", andrii, [flask_tag]),
    ("Міграції Alembic", olena, [orm]),
    ("Тестування застосунку", andrii, [python]),
]
for title, user, tags in data:
    db.session.add(Post(title=title, content=title, user=user, tags=tags))

db.session.commit()
print("posts:", db.session.scalar(db.select(db.func.count(Post.id))))
PY

step "П.13.3. Варіант 1: без .options() (окремий запуск flask shell, SQLALCHEMY_ECHO=1)"
SQLALCHEMY_ECHO=1 flask shell <<'PY' 2>&1 | grep -v "^Python \|^App: \|^Instance: "
from sqlalchemy import event, select
from app import db
from app.posts.models import Post
selects = []
event.listen(db.engine, "before_cursor_execute", lambda conn, cur, stmt, *a: selects.append(stmt) if stmt.lstrip().upper().startswith("SELECT") else None)
stmt = select(Post).order_by(Post.id.desc())
posts = db.session.scalars(stmt).all()
for post in posts:
    print(
        post.title,
        post.user.username,
        [tag.name for tag in post.tags],
    )

print(f"RESULT without options(): posts={len(posts)}, SELECT={len(selects)}")
PY

step "П.13.4. Варіант 2: joinedload(Post.user) + selectinload(Post.tags) (окремий запуск)"
SQLALCHEMY_ECHO=1 flask shell <<'PY' 2>&1 | grep -v "^Python \|^App: \|^Instance: "
from sqlalchemy import event, select
from sqlalchemy.orm import joinedload, selectinload
from app import db
from app.posts.models import Post
selects = []
event.listen(db.engine, "before_cursor_execute", lambda conn, cur, stmt, *a: selects.append(stmt) if stmt.lstrip().upper().startswith("SELECT") else None)
stmt = (
    select(Post)
    .options(
        joinedload(Post.user),
        selectinload(Post.tags),
    )
    .order_by(Post.id.desc())
)
posts = db.session.scalars(stmt).unique().all()
for post in posts:
    print(
        post.title,
        post.user.username,
        [tag.name for tag in post.tags],
    )

print(f"RESULT joinedload+selectinload: posts={len(posts)}, SELECT={len(selects)}")
PY
