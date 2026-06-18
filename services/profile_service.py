from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from models.favorite import favorites
from models.recipe import Recipe
from models.review import Review
from models.user import User
from utils.security import hash_password, verify_password


def get_user_profile(db: Session, user_id: int) -> dict:
    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()
    if user is None:
        raise ValueError("User not found")

    recipe_count = db.execute(
        select(func.count(Recipe.id)).where(Recipe.author_id == user_id)
    ).scalar_one()

    review_count = db.execute(
        select(func.count(Review.id)).where(Review.user_id == user_id)
    ).scalar_one()

    return {
        "user": user,
        "recipe_count": recipe_count,
        "review_count": review_count,
    }


def update_profile(
    db: Session,
    user_id: int,
    display_name: str,
    email: str,
) -> User:
    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()
    if user is None:
        raise ValueError("User not found")

    existing_email = db.execute(
        select(User).where(User.email == email, User.id != user_id)
    ).scalar_one_or_none()
    if existing_email is not None:
        raise ValueError("Email is already taken")

    user.display_name = display_name
    user.email = email
    db.commit()
    db.refresh(user)
    return user


def change_password(
    db: Session,
    user_id: int,
    current_password: str,
    new_password: str,
) -> bool:
    user = db.execute(
        select(User).where(User.id == user_id)
    ).scalar_one_or_none()
    if user is None:
        return False

    if not verify_password(current_password, user.password_hash):
        return False

    user.password_hash = hash_password(new_password)
    db.commit()
    return True


def get_user_favorites(db: Session, user_id: int) -> list[Recipe]:
    stmt = (
        select(Recipe)
        .join(favorites, favorites.c.recipe_id == Recipe.id)
        .where(favorites.c.user_id == user_id)
        .options(
            selectinload(Recipe.author),
            selectinload(Recipe.tags),
            selectinload(Recipe.reviews),
        )
        .order_by(Recipe.created_at.desc())
    )
    return list(db.execute(stmt).scalars().all())


def get_user_recipes(db: Session, user_id: int) -> list[Recipe]:
    stmt = (
        select(Recipe)
        .where(Recipe.author_id == user_id)
        .options(
            selectinload(Recipe.author),
            selectinload(Recipe.tags),
            selectinload(Recipe.reviews),
        )
        .order_by(Recipe.created_at.desc())
    )
    return list(db.execute(stmt).scalars().all())
