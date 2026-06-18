from sqlalchemy import select, func
from sqlalchemy.orm import Session

from config import settings
from models.tag import Tag
from models.user import User
from utils.security import hash_password


def seed_data(db: Session) -> None:
    admin = db.execute(
        select(User).where(User.username == settings.ADMIN_USERNAME)
    ).scalar_one_or_none()

    if not admin:
        admin = User(
            username=settings.ADMIN_USERNAME,
            email=settings.ADMIN_EMAIL,
            display_name="Admin",
            password_hash=hash_password(settings.ADMIN_PASSWORD),
            role="admin",
        )
        db.add(admin)
        db.commit()

    existing_tags = db.execute(select(func.count(Tag.id))).scalar()
    if existing_tags == 0:
        default_tags = [
            "Breakfast",
            "Lunch",
            "Dinner",
            "Dessert",
            "Vegetarian",
            "Vegan",
            "Gluten-Free",
            "Quick & Easy",
            "Comfort Food",
            "Healthy",
        ]
        for tag_name in default_tags:
            db.add(Tag(name=tag_name))
        db.commit()
