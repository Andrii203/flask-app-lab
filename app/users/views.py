from datetime import timedelta

from flask import request, render_template, redirect, url_for, session, flash, make_response

from flask_login import current_user, login_required, login_user, logout_user

from app import db
from . import user_bp
from .forms import LoginForm, RegistrationForm
from .models import User

COLOR_SCHEMES = ("light", "dark")


@user_bp.route("/hi/<string:name>")  # /users/hi/ivan?age=45
def greetings(name):
    name = name.upper()
    age = request.args.get("age", None, int)
    return render_template("users/hi.html", name=name, age=age)


@user_bp.route("/admin")
def admin():
    to_url = url_for("users.greetings", name="administrator", age=45, _external=True)
    print(to_url)
    return redirect(to_url)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data.strip(), email=form.email.data.strip().lower())
        user.hash_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f"Account created for {user.username}!", "success")
        return redirect(url_for("users.login"))
    return render_template("users/register.html", form=form, title="Register")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.email == form.email.data.strip().lower()))
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            session["username"] = user.username
            flash(f"Вітаємо, {user.username}! Ви успішно увійшли.", "success")
            next_page = request.args.get("next")
            if next_page and next_page.startswith("/") and not next_page.startswith("//"):
                return redirect(next_page)
            return redirect(url_for("users.account"))
        flash("Невірний email або пароль.", "danger")
    return render_template("users/login.html", form=form, title="Login")


@user_bp.route("/account")
@login_required
def account():
    scheme = request.cookies.get("color_scheme", "light")
    if scheme not in COLOR_SCHEMES:
        scheme = "light"
    return render_template("users/account.html", cookies=request.cookies, scheme=scheme)


@user_bp.route("/profile")
def profile():
    # старий маршрут (лабораторна №4) веде на сторінку профілю account
    return redirect(url_for("users.account"))


@user_bp.route("/list")
@login_required
def users_list():
    users = db.session.scalars(db.select(User).order_by(User.id)).all()
    return render_template("users/users_list.html", users=users)


@user_bp.route("/logout", methods=["GET", "POST"])
def logout():
    logout_user()
    session.pop("username", None)
    flash("Ви вийшли з системи.", "info")
    return redirect(url_for("users.login"))


@user_bp.route("/cookies/add", methods=["POST"])
@login_required
def add_cookie():
    key = request.form.get("key", "").strip()
    value = request.form.get("value", "")
    max_age = request.form.get("max_age", type=int)
    if not key:
        flash("Вкажіть ключ кукі.", "warning")
        return redirect(url_for("users.account"))
    response = make_response(redirect(url_for("users.account")))
    if max_age and max_age > 0:
        response.set_cookie(key, value, max_age=timedelta(seconds=max_age))
    else:
        response.set_cookie(key, value)
    flash(f"Кукі «{key}» додано.", "success")
    return response


@user_bp.route("/cookies/delete", methods=["POST"])
@login_required
def delete_cookie():
    key = request.form.get("key", "").strip()
    response = make_response(redirect(url_for("users.account")))
    if key and key in request.cookies:
        response.delete_cookie(key)
        flash(f"Кукі «{key}» видалено.", "success")
    else:
        flash(f"Кукі «{key}» не знайдено.", "warning")
    return response


@user_bp.route("/cookies/delete-all", methods=["POST"])
@login_required
def delete_all_cookies():
    response = make_response(redirect(url_for("users.account")))
    for key in request.cookies:
        if key != "session":  # сесію не чіпаємо, щоб користувач лишався в системі
            response.delete_cookie(key)
    flash("Усі кукі (крім сесії) видалено.", "success")
    return response


@user_bp.route("/theme/<scheme>")
def set_theme(scheme):
    if scheme not in COLOR_SCHEMES:
        flash("Невідома кольорова схема.", "warning")
        return redirect(url_for("users.account"))
    response = make_response(redirect(url_for("users.account")))
    response.set_cookie("color_scheme", scheme, max_age=timedelta(days=365))
    flash("Кольорову схему змінено.", "info")
    return response
