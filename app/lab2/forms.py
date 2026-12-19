from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Regexp

SUBJECTS = [
    ("", "— оберіть тему —"),
    ("question", "Питання"),
    ("cooperation", "Співпраця"),
    ("feedback", "Відгук"),
    ("other", "Інше"),
]


class ContactForm(FlaskForm):
    name = StringField(
        "Ім'я",
        validators=[DataRequired(message="Вкажіть ім'я."),
                    Length(min=2, max=50, message="Ім'я має містити від 2 до 50 символів.")],
    )
    email = StringField(
        "Email",
        validators=[DataRequired(message="Вкажіть email."), Email(message="Некоректний email.")],
    )
    phone = StringField(
        "Телефон",
        validators=[DataRequired(message="Вкажіть телефон."),
                    Regexp(r"^\+380\d{9}$", message="Формат телефону: +380XXXXXXXXX.")],
    )
    subject = SelectField(
        "Тема",
        choices=SUBJECTS,
        validators=[DataRequired(message="Оберіть тему.")],
    )
    message = TextAreaField(
        "Повідомлення",
        validators=[DataRequired(message="Напишіть повідомлення."),
                    Length(min=10, max=500, message="Повідомлення має містити від 10 до 500 символів.")],
    )
    submit = SubmitField("Надіслати")
