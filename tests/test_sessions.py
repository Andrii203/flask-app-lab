import unittest

from app import create_app

app = create_app("testing")


class SessionsCookiesTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def login(self, username="admin", password="password123"):
        return self.client.post(
            "/users/login", data={"username": username, "password": password}, follow_redirects=True
        )

    def test_profile_requires_login(self):
        response = self.client.get("/users/profile", follow_redirects=True)
        self.assertIn("Спочатку увійдіть".encode(), response.data)

    def test_login_success(self):
        response = self.login()
        self.assertEqual(response.status_code, 200)
        self.assertIn("Вітаємо, admin!".encode(), response.data)

    def test_login_wrong_password(self):
        response = self.login(password="wrong")
        self.assertIn("Невірне ім&#39;я користувача або пароль".encode(), response.data)

    def test_logout(self):
        self.login()
        response = self.client.post("/users/logout", follow_redirects=True)
        self.assertIn("Ви вийшли з системи".encode(), response.data)

    def test_add_and_delete_cookie(self):
        self.login()
        response = self.client.post(
            "/users/cookies/add", data={"key": "lang", "value": "uk", "max_age": "60"}, follow_redirects=True
        )
        self.assertIn(b"lang", response.data)
        response = self.client.post("/users/cookies/delete", data={"key": "lang"}, follow_redirects=True)
        self.assertIn("Кукі «lang» видалено".encode(), response.data)

    def test_dark_theme(self):
        self.login()
        response = self.client.get("/users/theme/dark", follow_redirects=True)
        self.assertIn(b"profile-dark", response.data)


if __name__ == "__main__":
    unittest.main()
