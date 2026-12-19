from flask import Blueprint, render_template, request, redirect, url_for

lab2_bp = Blueprint("lab2", __name__, template_folder="templates")

RESUME = {
    "name": "Андрій Волосянко",
    "position": "Junior Python Web Developer",
    "about": (
        "Студент 3 курсу спеціальності «Інженерія програмного забезпечення» (група ІПЗ-31). "
        "Цікавлюся бекенд-розробкою на Python, люблю розбиратися, як працюють вебзастосунки "
        "зсередини, і доводити проєкти до робочого стану."
    ),
    "education": [
        {"period": "2024 — дотепер", "place": "Спеціальність «Інженерія програмного забезпечення»",
         "details": "Бакалаврат, група ІПЗ-31"},
    ],
    "skills": ["Алгоритми та структури даних", "ООП", "Робота з Git", "Командна робота",
               "Англійська — B1"],
    "technologies": ["Python", "Flask", "Jinja2", "HTML5", "CSS3", "Bootstrap", "SQL",
                     "Git / GitHub", "Render"],
    "projects": [
        {"title": "Flask Lab App", "year": "2026",
         "text": "Навчальний вебзастосунок на Flask з лабораторними роботами курсу, розгорнутий на Render."},
        {"title": "Сайт-резюме", "year": "2026",
         "text": "Двосторінковий сайт з наслідуванням шаблонів Jinja2, Bootstrap і власними стилями."},
    ],
}


@lab2_bp.route("/")
def index():
    return redirect(url_for("lab2.resume"))


@lab2_bp.route("/resume")
def resume():
    return render_template("lab2/resume.html", title="Резюме", resume=RESUME)


@lab2_bp.route("/contacts", methods=["GET", "POST"])
def contacts():
    sent_name = None
    if request.method == "POST":
        # форма-заглушка: повідомлення нікуди не надсилається
        sent_name = request.form.get("name", "").strip() or "гість"
    return render_template("lab2/contacts.html", title="Контакти", sent_name=sent_name)
