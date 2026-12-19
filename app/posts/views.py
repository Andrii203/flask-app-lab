from flask import render_template, redirect, url_for, flash, session

from app import db
from . import post_bp
from .forms import PostForm, ConfirmDeleteForm, CATEGORY_CHOICES
from .models import Post

CATEGORY_NAMES = dict(CATEGORY_CHOICES)


@post_bp.route("")
def all_posts():
    stmt = db.select(Post).where(Post.is_active.is_(True)).order_by(Post.posted.desc())
    posts = db.session.scalars(stmt).all()
    return render_template("posts/all_posts.html", posts=posts, categories=CATEGORY_NAMES)


@post_bp.route("/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()
    if form.validate_on_submit():
        post = Post(
            title=form.title.data.strip(),
            content=form.content.data.strip(),
            is_active=form.enabled.data,
            posted=form.publish_date.data,
            category=form.category.data,
            author=session.get("username", "Anonymous"),
        )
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
    if form.validate_on_submit():
        post.title = form.title.data.strip()
        post.content = form.content.data.strip()
        post.is_active = form.enabled.data
        post.posted = form.publish_date.data
        post.category = form.category.data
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
