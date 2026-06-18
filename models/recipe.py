from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from database import Base

recipe_tags = Table(
    "recipe_tags",
    Base.metadata,
    Column("recipe_id", Integer, ForeignKey("recipes.id", ondelete="CASCADE"), primary_key=True),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text)
    prep_time = Column(Integer)
    cook_time = Column(Integer)
    servings = Column(Integer)
    author_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    author = relationship("User", back_populates="recipes", lazy="selectin")
    ingredients = relationship(
        "Ingredient",
        back_populates="recipe",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="Ingredient.sort_order",
    )
    steps = relationship(
        "Step",
        back_populates="recipe",
        lazy="selectin",
        cascade="all, delete-orphan",
        order_by="Step.step_number",
    )
    tags = relationship("Tag", secondary=recipe_tags, back_populates="recipes", lazy="selectin")
    reviews = relationship(
        "Review",
        back_populates="recipe",
        lazy="selectin",
        cascade="all, delete-orphan",
    )
    favorited_by = relationship("User", secondary="favorites", back_populates="favorites", lazy="selectin")
