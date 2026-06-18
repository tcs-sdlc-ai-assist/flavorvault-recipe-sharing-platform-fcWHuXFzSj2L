from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session, selectinload

from models.favorite import favorites
from models.ingredient import Ingredient
from models.recipe import Recipe, recipe_tags
from models.review import Review
from models.step import Step
from models.tag import Tag


def create_recipe(
    db: Session,
    user_id: int,
    title: str,
    description: str | None,
    prep_time: int | None,
    cook_time: int | None,
    servings: int | None,
    ingredients_data: list[dict],
    steps_data: list[dict],
    tags_str: str | None,
) -> Recipe:
    recipe = Recipe(
        title=title,
        description=description,
        prep_time=prep_time,
        cook_time=cook_time,
        servings=servings,
        author_id=user_id,
    )
    db.add(recipe)
    db.flush()

    for idx, ing in enumerate(ingredients_data):
        ingredient = Ingredient(
            recipe_id=recipe.id,
            quantity=ing.get("quantity", ""),
            unit=ing.get("unit", ""),
            name=ing.get("name", ""),
            sort_order=idx,
        )
        db.add(ingredient)

    for idx, step in enumerate(steps_data):
        step_obj = Step(
            recipe_id=recipe.id,
            step_number=idx + 1,
            instruction=step.get("instruction", ""),
        )
        db.add(step_obj)

    if tags_str:
        tag_names = list({t.strip().lower() for t in tags_str.split(",") if t.strip()})
        for tag_name in tag_names:
            tag = db.execute(
                select(Tag).where(Tag.name == tag_name)
            ).scalar_one_or_none()
            if tag is None:
                tag = Tag(name=tag_name)
                db.add(tag)
                db.flush()
            recipe.tags.append(tag)

    db.commit()
    db.refresh(recipe)
    return recipe


def get_recipe(db: Session, recipe_id: int) -> Recipe | None:
    stmt = (
        select(Recipe)
        .where(Recipe.id == recipe_id)
        .options(
            selectinload(Recipe.ingredients),
            selectinload(Recipe.steps),
            selectinload(Recipe.tags),
            selectinload(Recipe.reviews).selectinload(Review.user),
            selectinload(Recipe.author),
        )
    )
    return db.execute(stmt).scalar_one_or_none()


def list_recipes(
    db: Session,
    search: str | None = None,
    tag: str | None = None,
    sort: str = "newest",
    page: int = 1,
    per_page: int = 12,
) -> tuple[list[Recipe], int]:
    base_query = select(Recipe)

    if search:
        search_term = f"%{search}%"
        base_query = base_query.outerjoin(Recipe.ingredients).outerjoin(Recipe.tags).where(
            or_(
                Recipe.title.ilike(search_term),
                Ingredient.name.ilike(search_term),
                Tag.name.ilike(search_term),
            )
        ).group_by(Recipe.id)

    if tag:
        if search:
            base_query = base_query.where(Tag.name == tag.strip().lower())
        else:
            base_query = base_query.join(Recipe.tags).where(
                Tag.name == tag.strip().lower()
            ).group_by(Recipe.id)

    count_subquery = base_query.with_only_columns(func.count(func.distinct(Recipe.id)))
    total_count = db.execute(count_subquery).scalar_one()

    if sort == "highest_rated":
        base_query = (
            base_query
            .outerjoin(Review, Review.recipe_id == Recipe.id)
            .group_by(Recipe.id)
            .order_by(func.coalesce(func.avg(Review.rating), 0).desc())
        )
    elif sort == "most_reviewed":
        base_query = (
            base_query
            .outerjoin(Review, Review.recipe_id == Recipe.id)
            .group_by(Recipe.id)
            .order_by(func.count(Review.id).desc())
        )
    elif sort == "quickest":
        base_query = base_query.order_by(
            (func.coalesce(Recipe.prep_time, 0) + func.coalesce(Recipe.cook_time, 0)).asc()
        )
    else:
        base_query = base_query.order_by(Recipe.created_at.desc())

    offset = (page - 1) * per_page
    base_query = base_query.offset(offset).limit(per_page)

    recipe_ids_result = db.execute(
        base_query.with_only_columns(Recipe.id)
    ).scalars().all()

    if not recipe_ids_result:
        return [], total_count

    recipes_stmt = (
        select(Recipe)
        .where(Recipe.id.in_(recipe_ids_result))
        .options(
            selectinload(Recipe.ingredients),
            selectinload(Recipe.steps),
            selectinload(Recipe.tags),
            selectinload(Recipe.reviews),
            selectinload(Recipe.author),
        )
    )

    if sort == "newest":
        recipes_stmt = recipes_stmt.order_by(Recipe.created_at.desc())
    elif sort == "quickest":
        recipes_stmt = recipes_stmt.order_by(
            (func.coalesce(Recipe.prep_time, 0) + func.coalesce(Recipe.cook_time, 0)).asc()
        )

    recipes = db.execute(recipes_stmt).scalars().all()

    if sort in ("highest_rated", "most_reviewed"):
        id_order = {rid: idx for idx, rid in enumerate(recipe_ids_result)}
        recipes = sorted(recipes, key=lambda r: id_order.get(r.id, 0))

    return list(recipes), total_count


def update_recipe(
    db: Session,
    recipe_id: int,
    title: str,
    description: str | None,
    prep_time: int | None,
    cook_time: int | None,
    servings: int | None,
    ingredients_data: list[dict],
    steps_data: list[dict],
    tags_str: str | None,
) -> Recipe:
    recipe = db.execute(
        select(Recipe).where(Recipe.id == recipe_id)
    ).scalar_one_or_none()
    if recipe is None:
        raise ValueError("Recipe not found")

    recipe.title = title
    recipe.description = description
    recipe.prep_time = prep_time
    recipe.cook_time = cook_time
    recipe.servings = servings

    db.execute(delete(Ingredient).where(Ingredient.recipe_id == recipe_id))
    db.execute(delete(Step).where(Step.recipe_id == recipe_id))

    for idx, ing in enumerate(ingredients_data):
        ingredient = Ingredient(
            recipe_id=recipe.id,
            quantity=ing.get("quantity", ""),
            unit=ing.get("unit", ""),
            name=ing.get("name", ""),
            sort_order=idx,
        )
        db.add(ingredient)

    for idx, step in enumerate(steps_data):
        step_obj = Step(
            recipe_id=recipe.id,
            step_number=idx + 1,
            instruction=step.get("instruction", ""),
        )
        db.add(step_obj)

    recipe.tags.clear()
    if tags_str:
        tag_names = list({t.strip().lower() for t in tags_str.split(",") if t.strip()})
        for tag_name in tag_names:
            tag = db.execute(
                select(Tag).where(Tag.name == tag_name)
            ).scalar_one_or_none()
            if tag is None:
                tag = Tag(name=tag_name)
                db.add(tag)
                db.flush()
            recipe.tags.append(tag)

    db.commit()
    db.refresh(recipe)
    return recipe


def delete_recipe(db: Session, recipe_id: int) -> None:
    recipe = db.execute(
        select(Recipe).where(Recipe.id == recipe_id)
    ).scalar_one_or_none()
    if recipe is not None:
        db.delete(recipe)
        db.commit()


def toggle_favorite(db: Session, user_id: int, recipe_id: int) -> bool:
    existing = db.execute(
        select(favorites).where(
            favorites.c.user_id == user_id,
            favorites.c.recipe_id == recipe_id,
        )
    ).first()

    if existing is not None:
        db.execute(
            delete(favorites).where(
                favorites.c.user_id == user_id,
                favorites.c.recipe_id == recipe_id,
            )
        )
        db.commit()
        return False

    db.execute(
        favorites.insert().values(user_id=user_id, recipe_id=recipe_id)
    )
    db.commit()
    return True


def get_recipe_stats(db: Session, recipe_id: int) -> dict:
    result = db.execute(
        select(
            func.coalesce(func.avg(Review.rating), 0).label("avg_rating"),
            func.count(Review.id).label("review_count"),
        ).where(Review.recipe_id == recipe_id)
    ).one()
    return {
        "avg_rating": float(result.avg_rating),
        "review_count": result.review_count,
    }
