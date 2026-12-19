import unittest

import sqlalchemy as sa
from sqlalchemy.orm import joinedload, selectinload

from app import create_app, db
from app.posts.models import Post, Tag
from app.users.models import User


class RelationsTestCase(unittest.TestCase):
    """Лабораторна №8: зв'язки User-Post (1:N) та Post-Tag (M:N)."""

    def setUp(self):
        self.app = create_app("testing")
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
        self.client = self.app.test_client()
        self.u1 = User(username="user1", email="u1@example.com")
        self.u1.set_password("secret1")
        self.u2 = User(username="user2", email="u2@example.com")
        self.u2.set_password("secret2")
        self.tech, self.art, self.science = Tag(name="Tech"), Tag(name="Art"), Tag(name="Science")
        db.session.add_all([self.u1, self.u2, self.tech, self.art, self.science])
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _post(self, title, user=None, tags=()):
        post = Post(title=title, content="Текст", user=user, tags=list(tags))
        db.session.add(post)
        db.session.commit()
        return post

    def test_password_is_hashed(self):
        self.assertNotEqual(self.u1.password, "secret1")
        self.assertTrue(self.u1.check_password("secret1"))

    def test_user_posts_one_to_many(self):
        self._post("A", self.u2)
        self._post("B", self.u2)
        self._post("C", self.u1)
        self.assertEqual(sorted(p.title for p in self.u2.posts), ["A", "B"])
        self.assertEqual([p.title for p in self.u1.posts], ["C"])
        self.assertEqual(self._post("D").author, "Anonymous")

    def test_tags_many_to_many_append(self):
        post = self._post("Flask")
        post.tags.append(self.tech)
        post.tags.append(self.art)
        other = self._post("Python", tags=[self.tech])
        db.session.commit()
        self.assertEqual({t.name for t in post.tags}, {"Tech", "Art"})
        self.assertEqual({p.title for p in self.tech.posts}, {"Flask", "Python"})
        self.assertIn(other, self.tech.posts)

    def test_delete_user_deletes_posts(self):
        self._post("A", self.u2)
        db.session.delete(self.u2)
        db.session.commit()
        self.assertEqual(db.session.scalar(sa.select(sa.func.count(Post.id))), 0)

    def test_form_has_authors_and_tags_from_db(self):
        response = self.client.get("/post/create")
        html = response.data.decode()
        self.assertIn("user1", html)
        self.assertIn("user2", html)
        self.assertIn("Science", html)

    def test_create_post_with_author_and_tags(self):
        data = {"title": "Art of pop culture", "content": "test content", "enabled": "y",
                "publish_date": "2026-11-28T22:30", "category": "tech",
                "author_id": str(self.u1.id), "tags": [str(self.tech.id), str(self.art.id)]}
        response = self.client.post("/post/create", data=data, follow_redirects=True)
        self.assertIn(b"Post added successfully", response.data)
        self.assertIn(b"#Tech", response.data)
        post = db.session.scalar(sa.select(Post).where(Post.title == "Art of pop culture"))
        self.assertEqual(post.user, self.u1)
        self.assertEqual({t.name for t in post.tags}, {"Tech", "Art"})

    def test_update_post_tags(self):
        post = self._post("Old", self.u1, [self.tech])
        data = {"title": "New", "content": "x", "enabled": "y", "publish_date": "2026-11-28T22:30",
                "category": "news", "author_id": str(self.u2.id), "tags": [str(self.science.id)]}
        self.client.post(f"/post/{post.id}/update", data=data)
        db.session.refresh(post)
        self.assertEqual(post.user, self.u2)
        self.assertEqual([t.name for t in post.tags], ["Science"])

    def test_filter_by_tag(self):
        self._post("Tagged", self.u1, [self.art])
        self._post("Other", self.u1, [self.tech])
        html = self.client.get("/post?tag=Art").data.decode()
        self.assertIn("Tagged", html)
        self.assertNotIn("Other", html)

    def test_eager_loading_reduces_selects(self):
        for i in range(5):
            self._post(f"Post {i}", self.u1 if i % 2 else self.u2, [self.tech, self.art] if i == 0 else [self.tech])
        counter = {"n": 0}

        def count(conn, cursor, statement, *args):
            if statement.lstrip().upper().startswith("SELECT"):
                counter["n"] += 1

        sa.event.listen(db.engine, "before_cursor_execute", count)
        try:
            db.session.expire_all()
            db.session.close()
            for p in db.session.scalars(sa.select(Post).order_by(Post.id.desc())).all():
                (p.title, p.user.username, [t.name for t in p.tags])
            lazy = counter["n"]
            db.session.close()
            counter["n"] = 0
            stmt = sa.select(Post).options(joinedload(Post.user), selectinload(Post.tags)).order_by(Post.id.desc())
            for p in db.session.scalars(stmt).unique().all():
                (p.title, p.user.username, [t.name for t in p.tags])
            eager = counter["n"]
        finally:
            sa.event.remove(db.engine, "before_cursor_execute", count)
        self.assertEqual(eager, 2)
        self.assertGreater(lazy, eager)


if __name__ == "__main__":
    unittest.main()
