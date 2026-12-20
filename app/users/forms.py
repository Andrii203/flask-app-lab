from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp, ValidationError


class RegistrationForm(FlaskForm):
    username = StringField(
        "Ім'я користувача",
        validators=[
            DataRequired(message="Вкажіть ім'я користувача."),
            Length(min=3, max=20, message="Від 3 до 20 символів."),
            Regexp(r"^[A-Za-z][A-Za-z0-9_.]*$",
                   message="Лише латинські літери, цифри, крапка та _, починається з літери."),
        ],
    )
    email = StringField("Email", validators=[DataRequired(message="Вкажіть email."),
                                             Email(message="Некоректний email.")])
    password = PasswordField("Пароль", validators=[DataRequired(message="Вкажіть пароль."),
                                                   Length(min=6, message="Пароль має містити щонайменше 6 символів.")])
    confirm_password = PasswordField(
        "Підтвердження пароля",
        validators=[DataRequired(message="Повторіть пароль."), EqualTo("password", message="Паролі не збігаються.")],
    )
    submit = SubmitField("Зареєструватися")

    def validate_username(self, field):
        from app import db
        from .models import User

        if db.session.scalar(db.select(User).where(User.username == field.data)):
            raise ValidationError("Користувач з таким ім'ям уже існує.")

    def validate_email(self, field):
        from app import db
        from .models import User

        if db.session.scalar(db.select(User).where(User.email == field.data.lower())):
            raise ValidationError("Email уже зареєстровано.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(message="Вкажіть email."),
                                             Email(message="Некоректний email.")])
    password = PasswordField("Пароль", validators=[DataRequired(message="Вкажіть пароль.")])
    remember = BooleanField("Запам'ятати мене")
    submit = SubmitField("Увійти")
