from datetime import timedelta

from flask import request, render_template, redirect, url_for, session, flash, make_response

from . import user_bp

# Дані для входу (заглушка без бази даних)
VALID_USERS = {"admin": "password123"}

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


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if VALID_USERS.get(username) == password:
            session["username"] = username
            flash(f"Вітаємо, {username}! Ви успішно увійшли.", "success")
            return redirect(url_for("users.profile"))
        flash("Невірне ім'я користувача або пароль.", "danger")
        return redirect(url_for("users.login"))
    return render_template("users/login.html")


@user_bp.route("/profile")
def profile():
    if "username" not in session:
        flash("Спочатку увійдіть у систему.", "danger")
        return redirect(url_for("users.login"))
    scheme = request.cookies.get("color_scheme", "light")
    if scheme not in COLOR_SCHEMES:
        scheme = "light"
    return render_template(
        "users/profile.html",
        username=session["username"],
        cookies=request.cookies,
        scheme=scheme,
    )


@user_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("username", None)
    flash("Ви вийшли з системи.", "info")
    return redirect(url_for("users.login"))


def _require_login():
    if "username" not in session:
        flash("Спочатку увійдіть у систему.", "danger")
        return redirect(url_for("users.login"))
    return None


@user_bp.route("/cookies/add", methods=["POST"])
def add_cookie():
    denied = _require_login()
    if denied:
        return denied
    key = request.form.get("key", "").strip()
    value = request.form.get("value", "")
    max_age = request.form.get("max_age", type=int)
    if not key:
        flash("Вкажіть ключ кукі.", "warning")
        return redirect(url_for("users.profile"))
    response = make_response(redirect(url_for("users.profile")))
    if max_age and max_age > 0:
        response.set_cookie(key, value, max_age=timedelta(seconds=max_age))
    else:
        response.set_cookie(key, value)
    flash(f"Кукі «{key}» додано.", "success")
    return response


@user_bp.route("/cookies/delete", methods=["POST"])
def delete_cookie():
    denied = _require_login()
    if denied:
        return denied
    key = request.form.get("key", "").strip()
    response = make_response(redirect(url_for("users.profile")))
    if key and key in request.cookies:
        response.delete_cookie(key)
        flash(f"Кукі «{key}» видалено.", "success")
    else:
        flash(f"Кукі «{key}» не знайдено.", "warning")
    return response


@user_bp.route("/cookies/delete-all", methods=["POST"])
def delete_all_cookies():
    denied = _require_login()
    if denied:
        return denied
    response = make_response(redirect(url_for("users.profile")))
    for key in request.cookies:
        if key != "session":  # сесію не чіпаємо, щоб користувач лишався в системі
            response.delete_cookie(key)
    flash("Усі кукі (крім сесії) видалено.", "success")
    return response


@user_bp.route("/theme/<scheme>")
def set_theme(scheme):
    if scheme not in COLOR_SCHEMES:
        flash("Невідома кольорова схема.", "warning")
        return redirect(url_for("users.profile"))
    response = make_response(redirect(url_for("users.profile")))
    response.set_cookie("color_scheme", scheme, max_age=timedelta(days=365))
    flash("Кольорову схему змінено.", "info")
    return response
