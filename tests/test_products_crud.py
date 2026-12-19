import io
import os
import shutil
import tempfile
import unittest

from app import create_app

app = create_app("testing")


class ProductsCrudTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=False,
            PRODUCTS_DB=os.path.join(self.tmp, "products.json"),
        )
        self.client = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _data(self, **overrides):
        data = {"name": "Tablet", "content": "Планшет 11 дюймів", "price": "499.99",
                "category": "accessories", "quantity": "7"}
        data.update(overrides)
        return data

    def test_read_list_has_seed(self):
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)

    def test_create(self):
        response = self.client.post("/products/add", data=self._data(), follow_redirects=True)
        self.assertIn("Товар «Tablet» додано".encode(), response.data)
        self.assertIn(b"499.99", response.data)

    def test_create_with_image(self):
        data = self._data(image=(io.BytesIO(b"\x89PNG\r\n\x1a\n"), "pic.png"))
        response = self.client.post("/products/add", data=data, content_type="multipart/form-data",
                                    follow_redirects=True)
        self.assertIn(b"/products/static/uploads/", response.data)

    def test_create_validation(self):
        response = self.client.post("/products/add", data=self._data(name="ab", price="-5"))
        self.assertIn("щонайменше 3 символи".encode(), response.data)
        self.assertIn("додатною".encode(), response.data)

    def test_create_rejects_wrong_extension(self):
        data = self._data(image=(io.BytesIO(b"text"), "notes.txt"))
        response = self.client.post("/products/add", data=data, content_type="multipart/form-data")
        self.assertIn(b"PNG, JPG", response.data)

    def test_update(self):
        response = self.client.post("/products/1/edit", data=self._data(name="Laptop Pro", price="1300"),
                                    follow_redirects=True)
        self.assertIn("Товар «Laptop Pro» оновлено".encode(), response.data)
        self.assertIn(b"1300.00", response.data)

    def test_delete(self):
        response = self.client.post("/products/3/delete", follow_redirects=True)
        self.assertIn("Товар «PC» видалено".encode(), response.data)
        self.assertEqual(self.client.get("/products/3").status_code, 404)

    def test_not_found(self):
        self.assertEqual(self.client.get("/products/999").status_code, 404)
        self.assertEqual(self.client.get("/products/999/edit").status_code, 404)


class ContactFormTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False,
                          CONTACT_LOG=os.path.join(self.tmp, "contacts.log"))
        self.client = app.test_client()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_contact_valid_prg_and_log(self):
        data = {"name": "Андрій", "email": "student.test@gmail.com", "phone": "+380501234567",
                "subject": "question", "message": "Тестове повідомлення"}
        response = self.client.post("/lab2/contacts", data=data)
        self.assertEqual(response.status_code, 302)  # Post/Redirect/Get
        page = self.client.get("/lab2/contacts")
        self.assertIn("Повідомлення надіслано".encode(), page.data)

    def test_contact_invalid(self):
        response = self.client.post("/lab2/contacts", data={"name": "A", "email": "bad"})
        self.assertIn("Некоректний email".encode(), response.data)


if __name__ == "__main__":
    unittest.main()
