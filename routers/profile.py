import os

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from services.profile_service import (
    change_password,
    get_user_favorites,
    get_user_profile,
    get_user_recipes,
    update_profile,
)
from utils.dependencies import get_current_user
from utils.flash import get_flash, set_flash

router = APIRouter(tags=["profile"])

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
)


@router.get("/profile")
def profile_page(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    profile_data = get_user_profile(db, user.id)
    recipes = get_user_recipes(db, user.id)
    flash = get_flash(request)

    return templates.TemplateResponse(request, "profile/index.html", context={
        "user": user,
        "flash": flash,
        "profile": profile_data,
        "recipes": recipes,
        "stats": {
            "recipe_count": profile_data["recipe_count"],
            "review_count": profile_data["review_count"],
        },
    })


@router.get("/profile/favorites")
def favorites_page(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    fav_recipes = get_user_favorites(db, user.id)
    flash = get_flash(request)

    return templates.TemplateResponse(request, "profile/favorites.html", context={
        "user": user,
        "flash": flash,
        "recipes": fav_recipes,
    })


@router.post("/profile")
def update_profile_action(
    request: Request,
    display_name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        update_profile(db, user_id=user.id, display_name=display_name, email=email)
        response = RedirectResponse(url="/profile", status_code=303)
        set_flash(response, "Profile updated successfully!", "success")
        return response
    except ValueError as exc:
        response = RedirectResponse(url="/profile", status_code=303)
        set_flash(response, str(exc), "error")
        return response


@router.post("/profile/password")
def change_password_action(
    request: Request,
    current_password: str = Form(...),
    new_password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if new_password != confirm_password:
        response = RedirectResponse(url="/profile", status_code=303)
        set_flash(response, "New passwords do not match", "error")
        return response

    if len(new_password) < 6:
        response = RedirectResponse(url="/profile", status_code=303)
        set_flash(response, "New password must be at least 6 characters", "error")
        return response

    success = change_password(db, user_id=user.id, current_password=current_password, new_password=new_password)
    if not success:
        response = RedirectResponse(url="/profile", status_code=303)
        set_flash(response, "Current password is incorrect", "error")
        return response

    response = RedirectResponse(url="/profile", status_code=303)
    set_flash(response, "Password changed successfully!", "success")
    return response
