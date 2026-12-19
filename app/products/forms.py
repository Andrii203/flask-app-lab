from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, DecimalField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, InputRequired

CATEGORIES = [
    ("laptops", "Ноутбуки"),
    ("phones", "Смартфони"),
    ("pcs", "Комп'ютери"),
    ("accessories", "Аксесуари"),
]


class ProductForm(FlaskForm):
    name = StringField(
        "Назва",
        validators=[DataRequired(message="Вкажіть назву."),
                    Length(min=3, max=100, message="Назва має містити щонайменше 3 символи.")],
    )
    content = TextAreaField(
        "Опис",
        validators=[DataRequired(message="Додайте опис.")],
        render_kw={"rows": 5, "cols": 40},
    )
    price = DecimalField(
        "Ціна",
        places=2,
        validators=[InputRequired(message="Вкажіть ціну."),
                    NumberRange(min=0.01, message="Ціна має бути додатною.")],
    )
    category = SelectField("Категорія", choices=CATEGORIES, validators=[DataRequired()])
    quantity = IntegerField(
        "Кількість",
        validators=[InputRequired(message="Вкажіть кількість."),
                    NumberRange(min=0, message="Кількість не може бути від'ємною.")],
    )
    image = FileField(
        "Зображення",
        validators=[FileAllowed(["png", "jpg", "jpeg"], "Дозволені лише PNG, JPG і JPEG.")],
    )
    submit = SubmitField("Зберегти")


class DeleteForm(FlaskForm):
    submit = SubmitField("Видалити")
