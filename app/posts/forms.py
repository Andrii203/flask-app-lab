from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectField, SelectMultipleField, StringField, SubmitField, TextAreaField
from wtforms.fields import DateTimeLocalField
from wtforms.validators import DataRequired, Length

CATEGORY_CHOICES = [
    ("news", "Новина"),
    ("publication", "Публікація"),
    ("tech", "Технології"),
    ("other", "Інше"),
]

NO_AUTHOR = 0


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок",
        validators=[DataRequired(message="Вкажіть заголовок."),
                    Length(min=2, max=150, message="Заголовок має містити від 2 до 150 символів.")],
    )
    content = TextAreaField(
        "Текст поста",
        validators=[DataRequired(message="Напишіть текст поста.")],
        render_kw={"rows": 6},
    )
    enabled = BooleanField("Опублікувати (видимий на сайті)", default=True)
    publish_date = DateTimeLocalField(
        "Дата публікації",
        format="%Y-%m-%dT%H:%M",
        default=datetime.now,
        validators=[DataRequired(message="Вкажіть дату публікації.")],
    )
    category = SelectField("Категорія", choices=CATEGORY_CHOICES, default="other")
    author_id = SelectField("Автор", coerce=int, default=NO_AUTHOR)
    tags = SelectMultipleField("Теги", coerce=int)
    submit = SubmitField("Зберегти")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Списки авторів і тегів завантажуються з БД (синтаксис SQLAlchemy 2.0)
        from app import db
        from app.users.models import User
        from .models import Tag

        users = db.session.scalars(db.select(User).order_by(User.id)).all()
        self.author_id.choices = [(NO_AUTHOR, "— без автора (Anonymous) —")] + [(u.id, u.username) for u in users]
        tags = db.session.scalars(db.select(Tag).order_by(Tag.name)).all()
        self.tags.choices = [(t.id, t.name) for t in tags]


class ConfirmDeleteForm(FlaskForm):
    submit = SubmitField("Так, видалити")
