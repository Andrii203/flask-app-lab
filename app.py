from flask import Flask, render_template

from lab1 import lab1_bp
from lab2 import lab2_bp

app = Flask(__name__)

LABS = [
    {"num": 1, "title": "Вступ. Найпростіший Flask-додаток", "url": "/lab1/"},
    {"num": 2, "title": "Маршрутизація та шаблони", "url": "/lab2/"},
    {"num": 3, "title": "Модульна структура. Blueprints", "url": None},
    {"num": 4, "title": "Сесії та кукі", "url": None},
    {"num": 5, "title": "WTF-форми", "url": None},
    {"num": 6, "title": "ORM. SQLAlchemy. Операції CRUD", "url": None},
    {"num": 7, "title": "Зв'язки. Робота із міграціями", "url": None},
    {"num": 8, "title": "ORM. Зв'язки між моделями", "url": None},
    {"num": 9, "title": "Реєстрація і аутентифікація користувачів", "url": None},
]

app.register_blueprint(lab1_bp, url_prefix="/lab1")
app.register_blueprint(lab2_bp, url_prefix="/lab2")


@app.route("/")
def index():
    return render_template("index.html", labs=LABS)


if __name__ == "__main__":
    app.run(debug=True)
