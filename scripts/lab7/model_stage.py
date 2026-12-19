"""Допоміжний скрипт для відтворення ходу лабораторної №7 (scripts/lab7/demo.sh).

Записує у app/products/models.py стан моделей для певного етапу роботи
та вмикає/вимикає naming_convention у app/__init__.py.

    python scripts/lab7/model_stage.py <етап> [--naming on|off]

Етапи: 1 - Product; 2 - + Category та зв'язок; 3 - + active без server_default;
4 - active із server_default; 5 - + created_at з default=datetime.utcnow;
final - остаточний варіант (збережений демо-скриптом у $FINAL_MODELS).
"""
import os
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODELS = ROOT / "app" / "products" / "models.py"
INIT = ROOT / "app" / "__init__.py"

HEADER = '''from datetime import datetime

import sqlalchemy as sa
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app import db
'''

CATEGORY = '''

class Category(db.Model):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    products: Mapped[list["Product"]] = relationship("Product", back_populates="category")

    def __repr__(self):
        return f"<Category(name={self.name})>"
'''

PRODUCT_BASE = '''

class Product(db.Model):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
{extra}
    def __repr__(self):
        return f"<Product(name={{self.name}}, price={{self.price}})>"
'''

RELATION = '''
    category_id: Mapped[int | None] = mapped_column(ForeignKey("categories.id"))
    category: Mapped["Category"] = relationship("Category", back_populates="products")
'''
ACTIVE = "    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)\n"
ACTIVE_SD = "    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default=sa.true())\n"
CREATED = ("    created_at: Mapped[datetime] = mapped_column(\n"
           "        DateTime(timezone=True), nullable=False, default=datetime.utcnow)\n")

STAGES = {
    "1": "",
    "2": RELATION,
    "3": ACTIVE + RELATION,
    "4": ACTIVE_SD + RELATION,
    "5": ACTIVE_SD + CREATED + RELATION,
}


def write_models(stage):
    if stage == "final":
        shutil.copy(os.environ["FINAL_MODELS"], MODELS)
        return
    text = HEADER + (CATEGORY if stage != "1" else "") + PRODUCT_BASE.format(extra=STAGES[stage])
    MODELS.write_text(text, encoding="utf-8")


def set_naming(on):
    text = INIT.read_text(encoding="utf-8")
    with_naming = "    metadata = MetaData(naming_convention=NAMING_CONVENTION)\n"
    without = "    pass  # naming_convention ще не задано\n"
    text = text.replace(without, with_naming) if on else text.replace(with_naming, without)
    INIT.write_text(text, encoding="utf-8")


if __name__ == "__main__":
    write_models(sys.argv[1])
    if "--naming" in sys.argv:
        set_naming(sys.argv[sys.argv.index("--naming") + 1] == "on")
    print(f"[stage {sys.argv[1]}] models.py оновлено")
