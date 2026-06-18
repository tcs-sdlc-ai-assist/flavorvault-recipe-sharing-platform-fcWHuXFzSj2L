import math
import os

from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models.favorite import favorites
from models.user import User
from services.recipe_service import (
    create_recipe,
    delete_recipe,
    get_recipe,
    get_recipe_stats,
    list_recipes,
    toggle_favorite,
    update_recipe,
)
from services.review_service import get_reviews_for_recipe
from services.tag_service import get_all_tags
from utils.dependencies import get_current_user, optional_current_user
from utils.flash import get_flash, set_flash

router = APIRouter(tags=["recipes"])

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
)


def _parse_form_arrays(multi_form):
    ingredient_quantities = multi_form.getlist("ingredient_quantity[]")
    ingredient_units = multi_form.getlist("ingredient_unit[]")
    ingredient_names = multi_form.getlist("ingredient_name[]")
    step_instructions = multi_form.getlist("step_instruction[]")

    ingredients_data = []
    for i in range(len(ingredient_names)):
        name_val = ingredient_names[i] if i < len(ingredient_names) else ""
        if not name_val.strip():
            continue
        ingredients_data.append({
            "quantity": ingredient_quantities[i] if i < len(ingredient_quantities) else "",
            "unit": ingredient_units[i] if i < len(ingredient_units) else "",
            "name": name_val,
        })

    steps_data = []
    for instruction in step_instructions:
        if instruction.strip():
            steps_data.append({"instruction": instruction})

    return ingredients_data, steps_data


@router.get("/recipes")
def browse_recipes(
    request: Request,
    search: str | None = Query(None),
    tag: str | None = Query(None),
    sort: str = Query("newest"),
    page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
    user: User | None = Depends(optional_current_user),
):
    per_page = 12
    recipes_list, total = list_recipes(db, search=search, tag=tag, sort=sort, page=page, per_page=per_page)
    total_pages = max(1, math.ceil(total / per_page))
    all_tags = get_all_tags(db)
    flash = get_flash(request)

    return templates.TemplateResponse(request, "recipes/browse.html", context={
        "user": user,
        "flash": flash,
        "recipes": recipes_list,
        "total": total,
        "page": page,
        "total_pages": total_pages,
        "search": search or "",
        "tag": tag or "",
        "sort": sort,
        "tags": all_tags,
    })


@router.get("/recipes/new")
def create_recipe_page(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    all_tags = get_all_tags(db)
    flash = get_flash(request)
    return templates.TemplateResponse(request, "recipes/form.html", context={
        "user": user,
        "flash": flash,
        "tags": all_tags,
        "recipe": None,
        "edit_mode": False,
    })


@router.post("/recipes/new")
async def create_recipe_action(
    request: Request,
    title: str = Form(...),
    description: str = Form(""),
    prep_time: int = Form(0),
    cook_time: int = Form(0),
    servings: int = Form(1),
    tags: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    multi = await request.form()
    ingredients_data, steps_data = _parse_form_arrays(multi)

    if not ingredients_data:
        response = RedirectResponse(url="/recipes/new", status_code=303)
        set_flash(response, "At least one ingredient is required", "error")
        return response

    if not steps_data:
        response = RedirectResponse(url="/recipes/new", status_code=303)
        set_flash(response, "At least one step is required", "error")
        return response

    try:
        recipe = create_recipe(
            db,
            user_id=user.id,
            title=title,
            description=description or None,
            prep_time=prep_time,
            cook_time=cook_time,
            servings=servings,
            ingredients_data=ingredients_data,
            steps_data=steps_data,
            tags_str=tags or None,
        )
    except ValueError as exc:
        response = RedirectResponse(url="/recipes/new", status_code=303)
        set_flash(response, str(exc), "error")
        return response

    response = RedirectResponse(url=f"/recipes/{recipe.id}", status_code=303)
    set_flash(response, "Recipe created successfully!", "success")
    return response


@router.get("/recipes/{recipe_id}")
def recipe_detail(
    request: Request,
    recipe_id: int,
    review_page: int = Query(1, ge=1),
    db: Session = Depends(get_db),
    user: User | None = Depends(optional_current_user),
):
    recipe = get_recipe(db, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    reviews, review_total = get_reviews_for_recipe(db, recipe_id, page=review_page, per_page=10)
    review_total_pages = max(1, math.ceil(review_total / 10))
    stats = get_recipe_stats(db, recipe_id)

    is_favorited = False
    if user is not None:
        fav_row = db.execute(
            select(favorites).where(
                favorites.c.user_id == user.id,
                favorites.c.recipe_id == recipe_id,
            )
        ).first()
        is_favorited = fav_row is not None

    flash = get_flash(request)

    return templates.TemplateResponse(request, "recipes/detail.html", context={
        "user": user,
        "flash": flash,
        "recipe": recipe,
        "reviews": reviews,
        "review_page": review_page,
        "review_total_pages": review_total_pages,
        "is_favorited": is_favorited,
        "avg_rating": stats["avg_rating"],
        "review_count": stats["review_count"],
    })


@router.get("/recipes/{recipe_id}/edit")
def edit_recipe_page(
    request: Request,
    recipe_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    recipe = get_recipe(db, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    if recipe.author_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to edit this recipe")

    all_tags = get_all_tags(db)
    flash = get_flash(request)

    return templates.TemplateResponse(request, "recipes/form.html", context={
        "user": user,
        "flash": flash,
        "tags": all_tags,
        "recipe": recipe,
        "edit_mode": True,
    })


@router.post("/recipes/{recipe_id}/edit")
async def edit_recipe_action(
    request: Request,
    recipe_id: int,
    title: str = Form(...),
    description: str = Form(""),
    prep_time: int = Form(0),
    cook_time: int = Form(0),
    servings: int = Form(1),
    tags: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    recipe = get_recipe(db, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    if recipe.author_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to edit this recipe")

    multi = await request.form()
    ingredients_data, steps_data = _parse_form_arrays(multi)

    if not ingredients_data:
        response = RedirectResponse(url=f"/recipes/{recipe_id}/edit", status_code=303)
        set_flash(response, "At least one ingredient is required", "error")
        return response

    if not steps_data:
        response = RedirectResponse(url=f"/recipes/{recipe_id}/edit", status_code=303)
        set_flash(response, "At least one step is required", "error")
        return response

    try:
        update_recipe(
            db,
            recipe_id=recipe_id,
            title=title,
            description=description or None,
            prep_time=prep_time,
            cook_time=cook_time,
            servings=servings,
            ingredients_data=ingredients_data,
            steps_data=steps_data,
            tags_str=tags or None,
        )
    except ValueError as exc:
        response = RedirectResponse(url=f"/recipes/{recipe_id}/edit", status_code=303)
        set_flash(response, str(exc), "error")
        return response

    response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
    set_flash(response, "Recipe updated successfully!", "success")
    return response


@router.post("/recipes/{recipe_id}/delete")
def delete_recipe_action(
    request: Request,
    recipe_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    recipe = get_recipe(db, recipe_id)
    if recipe is None:
        raise HTTPException(status_code=404, detail="Recipe not found")

    if recipe.author_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this recipe")

    delete_recipe(db, recipe_id)
    response = RedirectResponse(url="/recipes", status_code=303)
    set_flash(response, "Recipe deleted successfully.", "success")
    return response


@router.post("/recipes/{recipe_id}/favorite")
def favorite_recipe_action(
    request: Request,
    recipe_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    is_now_favorited = toggle_favorite(db, user.id, recipe_id)
    if is_now_favorited:
        msg = "Recipe added to favorites!"
    else:
        msg = "Recipe removed from favorites."
    response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
    set_flash(response, msg, "success")
    return response
