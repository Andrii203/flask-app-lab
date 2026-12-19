import os
import uuid

from flask import render_template, abort, redirect, url_for, flash, current_app
from werkzeug.datastructures import FileStorage

from . import products_bp
from .forms import ProductForm, DeleteForm, CATEGORIES
from . import storage

CATEGORY_NAMES = dict(CATEGORIES)


def _uploads_dir():
    path = os.path.join(current_app.root_path, "products", "static", "uploads")
    os.makedirs(path, exist_ok=True)
    return path


def _save_image(file_storage):
    """Зберігає файл під унікальним ім'ям (UUID) і повертає відносний шлях."""
    ext = file_storage.filename.rsplit(".", 1)[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    file_storage.save(os.path.join(_uploads_dir(), filename))
    return f"uploads/{filename}"


def _remove_image(rel_path):
    if rel_path:
        full = os.path.join(current_app.root_path, "products", "static", rel_path)
        if os.path.exists(full):
            os.remove(full)


def _uploaded_file(form):
    data = form.image.data
    return data if isinstance(data, FileStorage) and data.filename else None


def _form_data(form):
    return {
        "name": form.name.data.strip(),
        "content": form.content.data.strip(),
        "price": float(round(form.price.data, 2)),
        "category": form.category.data,
        "quantity": form.quantity.data,
    }


@products_bp.route("/")
def products_list():
    products = storage.all_products()
    return render_template("products/products.html", products=products, categories=CATEGORY_NAMES)


@products_bp.route("/add", methods=["GET", "POST"])
def add_product():
    form = ProductForm()
    if form.validate_on_submit():
        data = _form_data(form)
        upload = _uploaded_file(form)
        data["image"] = _save_image(upload) if upload else None
        product_id = storage.add_product(data)
        flash(f"Товар «{data['name']}» додано.", "success")
        return redirect(url_for("products.detail_product", product_id=product_id))
    if form.is_submitted():
        flash("Товар не додано: виправте помилки у формі.", "danger")
    return render_template("products/product_form.html", form=form, title="Новий товар")


@products_bp.route("/<int:product_id>")
def detail_product(product_id):
    product = storage.get_product(product_id)
    if product is None:
        abort(404)
    return render_template(
        "products/detail_product.html",
        product=product,
        categories=CATEGORY_NAMES,
        delete_form=DeleteForm(),
    )


@products_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    product = storage.get_product(product_id)
    if product is None:
        abort(404)
    form = ProductForm(data={k: v for k, v in product.items() if k != "image"})
    if form.validate_on_submit():
        data = _form_data(form)
        upload = _uploaded_file(form)
        if upload:
            _remove_image(product.get("image"))
            data["image"] = _save_image(upload)
        storage.update_product(product_id, data)
        flash(f"Товар «{data['name']}» оновлено.", "success")
        return redirect(url_for("products.detail_product", product_id=product_id))
    if form.is_submitted():
        flash("Зміни не збережено: виправте помилки у формі.", "danger")
    return render_template(
        "products/product_form.html", form=form, title=f"Редагування: {product['name']}", product=product
    )


@products_bp.route("/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    product = storage.get_product(product_id)
    if product is None:
        abort(404)
    form = DeleteForm()
    if form.validate_on_submit():
        _remove_image(product.get("image"))
        storage.delete_product(product_id)
        flash(f"Товар «{product['name']}» видалено.", "success")
    else:
        flash("Не вдалося видалити товар.", "danger")
    return redirect(url_for("products.products_list"))


@products_bp.route("/db")
def products_db():
    """Лабораторна №7: дані таблиць categories та products із бази даних (SQLAlchemy ORM)."""
    from app import db
    from .models import Category, Product

    categories = db.session.scalars(db.select(Category).order_by(Category.id)).all()
    products = db.session.scalars(db.select(Product).order_by(Product.id)).all()
    return render_template("products/products_db.html", categories=categories, products=products)
