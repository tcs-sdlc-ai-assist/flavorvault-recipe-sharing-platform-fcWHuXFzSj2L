from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from models.recipe import Recipe
from models.review import Review
from models.user import User


def get_dashboard_stats(db: Session) -> dict:
    recipe_count = db.execute(
        select(func.count(Recipe.id))
    ).scalar_one()

    user_count = db.execute(
        select(func.count(User.id))
    ).scalar_one()

    review_count = db.execute(
        select(func.count(Review.id))
    ).scalar_one()

    one_week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recipes_this_week = db.execute(
        select(func.count(Recipe.id)).where(Recipe.created_at >= one_week_ago)
    ).scalar_one()

    return {
        "recipe_count": recipe_count,
        "user_count": user_count,
        "review_count": review_count,
        "recipes_this_week": recipes_this_week,
    }


def get_all_users(db: Session) -> list[User]:
    stmt = select(User).order_by(User.created_at.desc())
    return list(db.execute(stmt).scalars().all())


def delete_user(db: Session, user_id: int, current_admin_id: int) -> bool:
    if user_id == current_admin_id:
        return False

    first_admin = db.execute(
        select(User).where(User.role == "admin").order_by(User.id.asc())
    ).scalars().first()
    if first_admin is not None and first_admin.id == user_id:
        return False

    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()
    if user is None:
        return False

    db.delete(user)
    db.commit()
    return True


def get_recent_reviews(db: Session, limit: int = 20) -> list[Review]:
    stmt = (
        select(Review)
        .options(
            selectinload(Review.user),
            selectinload(Review.recipe),
        )
        .order_by(Review.created_at.desc())
        .limit(limit)
    )
    return list(db.execute(stmt).scalars().all())
