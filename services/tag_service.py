from sqlalchemy import select
from sqlalchemy.orm import Session

from models.tag import Tag


def get_all_tags(db: Session) -> list[Tag]:
    stmt = select(Tag).order_by(Tag.name)
    return list(db.execute(stmt).scalars().all())


def create_tag(db: Session, name: str) -> Tag:
    normalized = name.strip().lower()
    existing = db.execute(
        select(Tag).where(Tag.name == normalized)
    ).scalar_one_or_none()
    if existing is not None:
        raise ValueError("Tag already exists")

    tag = Tag(name=normalized)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag


def update_tag(db: Session, tag_id: int, name: str) -> Tag:
    tag = db.execute(
        select(Tag).where(Tag.id == tag_id)
    ).scalar_one_or_none()
    if tag is None:
        raise ValueError("Tag not found")

    normalized = name.strip().lower()
    existing = db.execute(
        select(Tag).where(Tag.name == normalized, Tag.id != tag_id)
    ).scalar_one_or_none()
    if existing is not None:
        raise ValueError("Tag name already exists")

    tag.name = normalized
    db.commit()
    db.refresh(tag)
    return tag


def delete_tag(db: Session, tag_id: int) -> None:
    tag = db.execute(
        select(Tag).where(Tag.id == tag_id)
    ).scalar_one_or_none()
    if tag is None:
        raise ValueError("Tag not found")

    tag.recipes.clear()
    db.delete(tag)
    db.commit()
