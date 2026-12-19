import unittest

import sqlalchemy as sa

from app import create_app, db
from app.products.models import Category, Product


class ProductsOrmTestCase(unittest.TestCase):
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

    def test_one_to_many_relationship(self):
        laptops = Category(name="Laptops")
        product = Product(name="Gaming Laptop", price=1500.0, active=False, category=laptops)
        db.session.add_all([laptops, product, Product(name="Pc", price=700)])
        db.session.commit()
        self.assertEqual(product.category.name, "Laptops")
        self.assertEqual([p.name for p in laptops.products], ["Gaming Laptop"])

    def test_defaults(self):
        product = Product(name="MAC", price=500)
        db.session.add(product)
        db.session.commit()
        self.assertTrue(product.active)
        self.assertIsNotNone(product.created_at)
        self.assertIsNone(product.category_id)

    def test_naming_convention(self):
        inspector = sa.inspect(db.engine)
        fk_names = [fk["name"] for fk in inspector.get_foreign_keys("products")]
        uq_names = [uq["name"] for uq in inspector.get_unique_constraints("categories")]
        self.assertIn("fk_products_category_id_categories", fk_names)
        self.assertIn("uq_categories_name", uq_names)

    def test_db_page(self):
        db.session.add(Product(name="iPhone 15", price=999.99, category=Category(name="Phones")))
        db.session.commit()
        response = self.client.get("/products/db")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"iPhone 15", response.data)
        self.assertIn(b"Phones", response.data)


if __name__ == "__main__":
    unittest.main()
