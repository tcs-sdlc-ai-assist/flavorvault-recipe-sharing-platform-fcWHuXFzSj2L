import os

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from services.admin_service import (
    delete_user,
    get_all_users,
    get_dashboard_stats,
    get_recent_reviews,
)
from services.review_service import delete_review
from services.tag_service import create_tag, delete_tag, get_all_tags, update_tag
from utils.dependencies import get_admin_user
from utils.flash import get_flash, set_flash

router = APIRouter(prefix="/admin", tags=["admin"])

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
)


@router.get("/dashboard")
def admin_dashboard(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_admin_user),
):
    stats = get_dashboard_stats(db)
    all_tags = get_all_tags(db)
    recent_reviews = get_recent_reviews(db)
    all_users = get_all_users(db)
    flash = get_flash(request)

    return templates.TemplateResponse(request, "admin/dashboard.html", context={
        "user": user,
        "flash": flash,
        "stats": stats,
        "tags": all_tags,
        "reviews": recent_reviews,
        "users": all_users,
    })


@router.post("/tags")
def create_tag_action(
    request: Request,
    name: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_admin_user),
):
    try:
        create_tag(db, name=name)
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, "Tag created successfully!", "success")
        return response
    except ValueError as exc:
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, str(exc), "error")
        return response


@router.post("/tags/{tag_id}/edit")
def edit_tag_action(
    request: Request,
    tag_id: int,
    name: str = Form(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_admin_user),
):
    try:
        update_tag(db, tag_id=tag_id, name=name)
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, "Tag updated successfully!", "success")
        return response
    except ValueError as exc:
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, str(exc), "error")
        return response


@router.post("/tags/{tag_id}/delete")
def delete_tag_action(
    request: Request,
    tag_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_admin_user),
):
    try:
        delete_tag(db, tag_id=tag_id)
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, "Tag deleted successfully.", "success")
        return response
    except ValueError as exc:
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, str(exc), "error")
        return response


@router.post("/reviews/{review_id}/delete")
def admin_delete_review_action(
    request: Request,
    review_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_admin_user),
):
    delete_review(db, review_id)
    response = RedirectResponse(url="/admin/dashboard", status_code=303)
    set_flash(response, "Review deleted successfully.", "success")
    return response


@router.post("/users/{user_id}/delete")
def admin_delete_user_action(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_admin_user),
):
    success = delete_user(db, user_id=user_id, current_admin_id=user.id)
    if not success:
        response = RedirectResponse(url="/admin/dashboard", status_code=303)
        set_flash(response, "Cannot delete this user.", "error")
        return response

    response = RedirectResponse(url="/admin/dashboard", status_code=303)
    set_flash(response, "User deleted successfully.", "success")
    return response
