import unittest

from app import create_app, db
from app.users.models import User


class SessionsCookiesTestCase(unittest.TestCase):
    """Кукі та тема профілю (лабораторна №4), тепер за входом через Flask-Login."""

    def setUp(self):
        self.app = create_app("testing")
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        user = User(username="admin", email="admin@example.com")
        user.hash_password("password123")
        db.session.add(user)
        db.session.commit()
        self.client = self.app.test_client()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self, email="admin@example.com", password="password123"):
        return self.client.post("/users/login", data={"email": email, "password": password}, follow_redirects=True)

    def test_profile_requires_login(self):
        response = self.client.get("/users/profile", follow_redirects=True)
        self.assertIn("Будь ласка, увійдіть".encode(), response.data)

    def test_add_and_delete_cookie(self):
        self.login()
        response = self.client.post(
            "/users/cookies/add", data={"key": "lang", "value": "uk", "max_age": "60"}, follow_redirects=True
        )
        self.assertIn(b"lang", response.data)
        response = self.client.post("/users/cookies/delete", data={"key": "lang"}, follow_redirects=True)
        self.assertIn("Кукі «lang» видалено".encode(), response.data)

    def test_cookies_require_login(self):
        response = self.client.post("/users/cookies/add", data={"key": "a", "value": "b"})
        self.assertEqual(response.status_code, 302)
        self.assertIn("/users/login", response.headers["Location"])

    def test_dark_theme(self):
        self.login()
        response = self.client.get("/users/theme/dark", follow_redirects=True)
        self.assertIn(b"profile-dark", response.data)


if __name__ == "__main__":
    unittest.main()
