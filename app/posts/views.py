from flask import render_template, redirect, request, url_for, flash, session
from sqlalchemy.orm import joinedload, selectinload

from app import db
from app.users.models import User
from . import post_bp
from .forms import PostForm, ConfirmDeleteForm, CATEGORY_CHOICES, NO_AUTHOR
from .models import Post, Tag

CATEGORY_NAMES = dict(CATEGORY_CHOICES)


def _selected_tags(form):
    if not form.tags.data:
        return []
    return list(db.session.scalars(db.select(Tag).where(Tag.id.in_(form.tags.data))))


def _fill_post(post, form):
    post.title = form.title.data.strip()
    post.content = form.content.data.strip()
    post.is_active = form.enabled.data
    post.posted = form.publish_date.data
    post.category = form.category.data
    post.user_id = form.author_id.data or None
    post.tags = _selected_tags(form)


@post_bp.route("")
def all_posts():
    # автори та теги завантажуються заздалегідь (без N+1 запитів)
    stmt = (
        db.select(Post)
        .options(joinedload(Post.user), selectinload(Post.tags))
        .where(Post.is_active.is_(True))
    )
    tag = request.args.get("tag")
    if tag:
        stmt = stmt.where(Post.tags.any(Tag.name == tag))
    stmt = stmt.order_by(Post.posted.desc())
    posts = db.session.scalars(stmt).all()
    return render_template("posts/all_posts.html", posts=posts, categories=CATEGORY_NAMES, active_tag=tag)


@post_bp.route("/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()
    if not form.is_submitted() and session.get("username"):
        # якщо користувач увійшов, він обирається автором за замовчуванням
        current = db.session.scalar(db.select(User).where(User.username == session["username"]))
        if current:
            form.author_id.data = current.id
    if form.validate_on_submit():
        post = Post()
        _fill_post(post, form)
        db.session.add(post)
        db.session.commit()
        flash("Post added successfully", "success")
        return redirect(url_for("posts.detail_post", post_id=post.id))
    return render_template("posts/add_post.html", form=form, title="Новий пост")


@post_bp.route("/<int:post_id>")
def detail_post(post_id):
    post = db.get_or_404(Post, post_id)
    return render_template("posts/detail_post.html", post=post, categories=CATEGORY_NAMES)


@post_bp.route("/<int:post_id>/update", methods=["GET", "POST"])
def update_post(post_id):
    post = db.get_or_404(Post, post_id)
    form = PostForm(obj=post)
    if not form.is_submitted():
        form.publish_date.data = post.posted
        form.enabled.data = post.is_active
        form.author_id.data = post.user_id or NO_AUTHOR
        form.tags.data = [t.id for t in post.tags]
    if form.validate_on_submit():
        _fill_post(post, form)
        db.session.commit()
        flash("Post updated successfully", "success")
        return redirect(url_for("posts.detail_post", post_id=post.id))
    return render_template("posts/add_post.html", form=form, title=f"Редагування: {post.title}", post=post)


@post_bp.route("/<int:post_id>/delete", methods=["GET", "POST"])
def delete_post(post_id):
    post = db.get_or_404(Post, post_id)
    form = ConfirmDeleteForm()
    if form.validate_on_submit():
        db.session.delete(post)
        db.session.commit()
        flash(f"Post «{post.title}» deleted", "success")
        return redirect(url_for("posts.all_posts"))
    return render_template("posts/delete_confirm.html", post=post, form=form)
