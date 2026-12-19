from datetime import datetime

from flask_wtf import FlaskForm
from wtforms import BooleanField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.fields import DateTimeLocalField
from wtforms.validators import DataRequired, Length

CATEGORY_CHOICES = [
    ("news", "Новина"),
    ("publication", "Публікація"),
    ("tech", "Технології"),
    ("other", "Інше"),
]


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
    submit = SubmitField("Зберегти")


class ConfirmDeleteForm(FlaskForm):
    submit = SubmitField("Так, видалити")
