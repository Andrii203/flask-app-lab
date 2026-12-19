import logging
import os

from flask import Blueprint, render_template, redirect, url_for, flash, current_app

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


def _contact_logger():
    logger = logging.getLogger("contacts")
    path = os.path.abspath(current_app.config["CONTACT_LOG"])
    if not any(getattr(h, "baseFilename", None) == path for h in logger.handlers):
        for old in list(logger.handlers):
            logger.removeHandler(old)
            old.close()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        handler = logging.FileHandler(path, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger


@lab2_bp.route("/contacts", methods=["GET", "POST"])
def contacts():
    from .forms import ContactForm

    form = ContactForm()
    if form.validate_on_submit():
        _contact_logger().info(
            "name=%s | email=%s | phone=%s | subject=%s | message=%s",
            form.name.data, form.email.data, form.phone.data, form.subject.data,
            form.message.data.replace("\n", " "),
        )
        flash(f"Дякую, {form.name.data}! Повідомлення надіслано та записано.", "success")
        return redirect(url_for("lab2.contacts"))  # Post/Redirect/Get
    if form.is_submitted():
        flash("Повідомлення не надіслано: виправте помилки у формі.", "danger")
    return render_template("lab2/contacts.html", title="Контакти", form=form)
