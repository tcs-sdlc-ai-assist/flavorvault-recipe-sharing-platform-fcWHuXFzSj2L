from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from database import Base


class Ingredient(Base):
    __tablename__ = "ingredients"

    id = Column(Integer, primary_key=True, index=True)
    recipe_id = Column(Integer, ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(String(50))
    unit = Column(String(50))
    name = Column(String(200), nullable=False)
    sort_order = Column(Integer, default=0)

    recipe = relationship("Recipe", back_populates="ingredients", lazy="selectin")
