from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from models.review import Review


def create_review(
    db: Session,
    recipe_id: int,
    user_id: int,
    rating: int,
    text: str | None = None,
) -> Review:
    existing = db.execute(
        select(Review).where(
            Review.recipe_id == recipe_id,
            Review.user_id == user_id,
        )
    ).scalar_one_or_none()
    if existing is not None:
        raise ValueError("You have already reviewed this recipe")

    review = Review(
        recipe_id=recipe_id,
        user_id=user_id,
        rating=rating,
        text=text,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return review


def update_review(
    db: Session,
    review_id: int,
    rating: int | None = None,
    text: str | None = None,
) -> Review:
    review = db.execute(
        select(Review).where(Review.id == review_id)
    ).scalar_one_or_none()
    if review is None:
        raise ValueError("Review not found")

    if rating is not None:
        review.rating = rating
    if text is not None:
        review.text = text

    db.commit()
    db.refresh(review)
    return review


def delete_review(db: Session, review_id: int) -> None:
    review = db.execute(
        select(Review).where(Review.id == review_id)
    ).scalar_one_or_none()
    if review is not None:
        db.delete(review)
        db.commit()


def get_reviews_for_recipe(
    db: Session,
    recipe_id: int,
    page: int = 1,
    per_page: int = 10,
) -> tuple[list[Review], int]:
    total_count = db.execute(
        select(func.count(Review.id)).where(Review.recipe_id == recipe_id)
    ).scalar_one()

    offset = (page - 1) * per_page
    stmt = (
        select(Review)
        .where(Review.recipe_id == recipe_id)
        .options(selectinload(Review.user))
        .order_by(Review.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )
    reviews = db.execute(stmt).scalars().all()
    return list(reviews), total_count
