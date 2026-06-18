from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, field_validator


class IngredientInput(BaseModel):
    quantity: str
    unit: str
    name: str


class StepInput(BaseModel):
    instruction: str


class RecipeCreate(BaseModel):
    title: str
    description: str
    prep_time: int
    cook_time: int
    servings: int
    ingredients: list[IngredientInput]
    steps: list[StepInput]
    tags: Optional[str] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if len(v) < 1 or len(v) > 200:
            raise ValueError("Title must be between 1 and 200 characters")
        return v

    @field_validator("prep_time")
    @classmethod
    def validate_prep_time(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Prep time must be >= 0")
        return v

    @field_validator("cook_time")
    @classmethod
    def validate_cook_time(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Cook time must be >= 0")
        return v

    @field_validator("servings")
    @classmethod
    def validate_servings(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Servings must be >= 1")
        return v

    @field_validator("ingredients")
    @classmethod
    def validate_ingredients(cls, v: list[IngredientInput]) -> list[IngredientInput]:
        if len(v) < 1:
            raise ValueError("At least one ingredient is required")
        return v

    @field_validator("steps")
    @classmethod
    def validate_steps(cls, v: list[StepInput]) -> list[StepInput]:
        if len(v) < 1:
            raise ValueError("At least one step is required")
        return v


class RecipeUpdate(BaseModel):
    title: str
    description: str
    prep_time: int
    cook_time: int
    servings: int
    ingredients: list[IngredientInput]
    steps: list[StepInput]
    tags: Optional[str] = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, v: str) -> str:
        if len(v) < 1 or len(v) > 200:
            raise ValueError("Title must be between 1 and 200 characters")
        return v

    @field_validator("prep_time")
    @classmethod
    def validate_prep_time(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Prep time must be >= 0")
        return v

    @field_validator("cook_time")
    @classmethod
    def validate_cook_time(cls, v: int) -> int:
        if v < 0:
            raise ValueError("Cook time must be >= 0")
        return v

    @field_validator("servings")
    @classmethod
    def validate_servings(cls, v: int) -> int:
        if v < 1:
            raise ValueError("Servings must be >= 1")
        return v

    @field_validator("ingredients")
    @classmethod
    def validate_ingredients(cls, v: list[IngredientInput]) -> list[IngredientInput]:
        if len(v) < 1:
            raise ValueError("At least one ingredient is required")
        return v

    @field_validator("steps")
    @classmethod
    def validate_steps(cls, v: list[StepInput]) -> list[StepInput]:
        if len(v) < 1:
            raise ValueError("At least one step is required")
        return v


class IngredientResponse(BaseModel):
    id: int
    quantity: str
    unit: str
    name: str
    sort_order: int

    model_config = ConfigDict(from_attributes=True)


class StepResponse(BaseModel):
    id: int
    step_number: int
    instruction: str

    model_config = ConfigDict(from_attributes=True)


class TagResponse(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class RecipeResponse(BaseModel):
    id: int
    title: str
    description: str
    prep_time: int
    cook_time: int
    servings: int
    author_id: int
    created_at: datetime
    updated_at: datetime
    ingredients: list[IngredientResponse]
    steps: list[StepResponse]
    tags: list[TagResponse]
    avg_rating: Optional[float] = None
    review_count: int = 0

    model_config = ConfigDict(from_attributes=True)
