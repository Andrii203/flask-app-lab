from flask import request, render_template

LABS = [
    {"num": 1, "title": "Вступ. Найпростіший Flask-додаток", "url": "/lab1/"},
    {"num": 2, "title": "Маршрутизація та шаблони", "url": "/lab2/"},
    {"num": 3, "title": "Модульна структура. Blueprints", "url": "/homepage"},
    {"num": 4, "title": "Сесії та кукі", "url": "/users/login"},
    {"num": 5, "title": "WTF-форми", "url": "/products/"},
    {"num": 6, "title": "ORM. SQLAlchemy. Операції CRUD", "url": "/post"},
    {"num": 7, "title": "Зв'язки. Робота із міграціями", "url": "/products/db"},
    {"num": 8, "title": "ORM. Зв'язки між моделями", "url": "/post"},
    {"num": 9, "title": "Реєстрація і аутентифікація користувачів", "url": "/users/register"},
]


def main():
    return render_template("index.html", labs=LABS)


def home():
    """View for the Home page of your website."""
    agent = request.user_agent
    return render_template("homepage.html", agent=agent)


def register(app):
    app.add_url_rule("/", "main", main)
    app.add_url_rule("/homepage", "home", home)
