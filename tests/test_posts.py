import unittest
from datetime import datetime

from app import create_app, db
from app.posts.models import Post
from app.users.models import User


class PostsTestCase(unittest.TestCase):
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

    def _add(self, title="Перший пост", is_active=True, posted=None):
        post = Post(title=title, content="Текст поста для тесту", category="tech", is_active=is_active,
                    posted=posted or datetime(2026, 11, 1, 12, 0))
        db.session.add(post)
        db.session.commit()
        return post

    def _form(self, **overrides):
        data = {"title": "Новий пост", "content": "Зміст нового поста", "enabled": "y",
                "publish_date": "2026-11-05T10:30", "category": "news"}
        data.update(overrides)
        return data

    def test_create_post(self):
        response = self.client.post("/post/create", data=self._form(), follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Post added successfully", response.data)
        post = db.session.scalar(db.select(Post).where(Post.title == "Новий пост"))
        self.assertIsNotNone(post)
        self.assertEqual(post.author, "Anonymous")
        self.assertEqual(post.category, "news")

    def test_create_post_with_author(self):
        user = User(username="admin", email="admin@example.com", password="x")
        db.session.add(user)
        db.session.commit()
        self.client.post("/post/create", data=self._form(title="Пост адміна", author_id=str(user.id)))
        post = db.session.scalar(db.select(Post).where(Post.title == "Пост адміна"))
        self.assertEqual(post.author, "admin")
        self.assertEqual(post.user, user)

    def test_create_post_validation(self):
        response = self.client.post("/post/create", data=self._form(title=""))
        self.assertIn("Вкажіть заголовок".encode(), response.data)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Post.id))), 0)

    def test_list_only_active_sorted_desc(self):
        self._add("Старий пост", posted=datetime(2026, 1, 1))
        self._add("Свіжий пост", posted=datetime(2026, 12, 1))
        self._add("Прихований пост", is_active=False)
        response = self.client.get("/post")
        html = response.data.decode()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Прихований Пост", html)
        self.assertLess(html.index("Свіжий Пост"), html.index("Старий Пост"))

    def test_detail_post(self):
        post = self._add()
        response = self.client.get(f"/post/{post.id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Перший пост".encode(), response.data)

    def test_update_post(self):
        post = self._add()
        response = self.client.post(f"/post/{post.id}/update", data=self._form(title="Оновлений пост"),
                                    follow_redirects=True)
        self.assertIn(b"Post updated successfully", response.data)
        self.assertEqual(db.session.get(Post, post.id).title, "Оновлений пост")

    def test_update_form_prefilled(self):
        post = self._add()
        response = self.client.get(f"/post/{post.id}/update")
        self.assertIn("Перший пост".encode(), response.data)
        self.assertIn(b"2026-11-01T12:00", response.data)

    def test_delete_confirm_and_delete(self):
        post = self._add()
        confirm = self.client.get(f"/post/{post.id}/delete")
        self.assertIn("Видалити пост?".encode(), confirm.data)
        response = self.client.post(f"/post/{post.id}/delete", follow_redirects=True)
        self.assertIn(b"deleted", response.data)
        self.assertIsNone(db.session.get(Post, post.id))

    def test_404(self):
        response = self.client.get("/post/999")
        self.assertEqual(response.status_code, 404)
        self.assertIn("Сторінку не знайдено".encode(), response.data)

    def test_repr(self):
        self.assertEqual(repr(Post(title="ORM")), "<Post(title=ORM)>")


if __name__ == "__main__":
    unittest.main()
