from flask_login import UserMixin
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from werkzeug.security import check_password_hash as werkzeug_check

from app import bcrypt, db, login_manager


@login_manager.user_loader
def user_loader(user_id):
    """Flask-Login: завантаження поточного користувача за id, збереженим у сесії."""
    return db.session.get(User, int(user_id))


class User(db.Model, UserMixin):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)  # зберігається хеш пароля

    # Один користувач — багато постів (One-to-Many)
    posts: Mapped[list["Post"]] = relationship(back_populates="user", cascade="all, delete-orphan")

    def hash_password(self, raw_password):
        """Хешування пароля за допомогою Flask-Bcrypt."""
        self.password = bcrypt.generate_password_hash(raw_password).decode("utf-8")

    # сумісність із попередньою лабораторною
    set_password = hash_password

    def check_password(self, raw_password):
        if self.password.startswith("$2"):
            return bcrypt.check_password_hash(self.password, raw_password)
        # старі облікові записи, створені до підключення Flask-Bcrypt
        return werkzeug_check(self.password, raw_password)

    def __repr__(self):
        return f"<User(username={self.username}, email={self.email})>"
