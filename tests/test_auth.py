import unittest

from flask_login import current_user

from app import bcrypt, create_app, db
from app.users.models import User


class AuthTestCase(unittest.TestCase):
    """Лабораторна №9: реєстрація, вхід, вихід (Flask-Bcrypt + Flask-Login)."""

    def setUp(self):
        self.app = create_app("testing")
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def register(self, username="andrii", email="andrii@example.com", password="secret123", confirm=None):
        return self.client.post(
            "/users/register",
            data={"username": username, "email": email, "password": password,
                  "confirm_password": confirm if confirm is not None else password},
            follow_redirects=True,
        )

    def login(self, email="andrii@example.com", password="secret123", remember=False):
        data = {"email": email, "password": password}
        if remember:
            data["remember"] = "y"
        return self.client.post("/users/login", data=data, follow_redirects=True)

    # --- Views Tests -------------------------------------------------------
    def test_register_page_loads(self):
        response = self.client.get("/users/register")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Реєстрація".encode(), response.data)
        self.assertIn(b'name="confirm_password"', response.data)

    def test_login_page_loads(self):
        response = self.client.get("/users/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'name="email"', response.data)
        self.assertIn(b'name="remember"', response.data)

    # --- Збереження користувача у БД --------------------------------------
    def test_register_saves_user_with_hashed_password(self):
        response = self.register()
        self.assertIn(b"Account created for andrii!", response.data)
        user = db.session.scalar(db.select(User).where(User.email == "andrii@example.com"))
        self.assertIsNotNone(user)
        self.assertEqual(user.username, "andrii")
        self.assertNotEqual(user.password, "secret123")
        self.assertTrue(user.password.startswith("$2"))
        self.assertTrue(bcrypt.check_password_hash(user.password, "secret123"))
        self.assertTrue(user.check_password("secret123"))
        self.assertFalse(user.check_password("wrong"))

    def test_register_duplicate_email_and_username(self):
        self.register()
        response = self.register(username="andrii", email="andrii@example.com")
        self.assertIn("Email уже зареєстровано.".encode(), response.data)
        self.assertIn("Користувач з таким ім&#39;ям уже існує.".encode(), response.data)
        self.assertEqual(db.session.scalar(db.select(db.func.count(User.id))), 1)

    def test_register_validation_errors(self):
        response = self.register(username="1", email="not-an-email", password="123", confirm="321")
        self.assertIn("Некоректний email.".encode(), response.data)
        self.assertIn("Паролі не збігаються.".encode(), response.data)
        self.assertIn("щонайменше 6 символів".encode(), response.data)
        self.assertEqual(db.session.scalar(db.select(db.func.count(User.id))), 0)

    # --- Вхід і вихід ------------------------------------------------------
    def test_login_and_logout(self):
        self.register()
        with self.client:
            response = self.login()
            self.assertIn("Вітаємо, andrii!".encode(), response.data)
            self.assertIn(b"andrii@example.com", response.data)  # сторінка account
            self.assertTrue(current_user.is_authenticated)
            self.assertEqual(current_user.username, "andrii")
            self.assertIn("Вихід".encode(), response.data)
            self.assertNotIn("Реєстрація</a>".encode(), response.data)

            response = self.client.get("/users/logout", follow_redirects=True)
            self.assertIn("Ви вийшли з системи".encode(), response.data)
            self.assertFalse(current_user.is_authenticated)

    def test_login_wrong_password(self):
        self.register()
        with self.client:
            response = self.login(password="wrong-pass")
            self.assertIn("Невірний email або пароль.".encode(), response.data)
            self.assertFalse(current_user.is_authenticated)

    def test_remember_me_sets_cookie(self):
        self.register()
        self.login(remember=True)
        self.assertIsNotNone(self.client.get_cookie("remember_token"))

    def test_protected_pages_require_login(self):
        for url in ("/users/account", "/users/list"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertIn("/users/login?next=", response.headers["Location"])

    def test_next_redirect_after_login(self):
        self.register()
        response = self.client.post("/users/login?next=/users/list",
                                    data={"email": "andrii@example.com", "password": "secret123"})
        self.assertEqual(response.headers["Location"], "/users/list")

    def test_authenticated_user_redirected_from_register_and_login(self):
        self.register()
        self.login()
        for url in ("/users/register", "/users/login"):
            response = self.client.get(url)
            self.assertEqual(response.status_code, 302)
            self.assertTrue(response.headers["Location"].endswith("/users/account"))

    def test_users_list_shows_all_and_count(self):
        self.register()
        self.register(username="olena", email="olena@example.com")
        self.client.get("/users/logout")
        self.login()
        response = self.client.get("/users/list")
        self.assertIn("Усього: 2".encode(), response.data)
        self.assertIn(b"olena@example.com", response.data)

    def test_users_list_empty_message(self):
        from flask import render_template

        with self.app.test_request_context("/users/list"):
            html = render_template("users/users_list.html", users=[])
        self.assertIn("Зареєстрованих користувачів поки немає.", html)
        self.assertIn("Усього: 0", html)


if __name__ == "__main__":
    unittest.main()
