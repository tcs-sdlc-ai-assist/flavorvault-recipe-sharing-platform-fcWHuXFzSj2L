import os

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models.review import Review
from models.user import User
from services.review_service import create_review, delete_review, update_review
from utils.dependencies import get_current_user
from utils.flash import set_flash

router = APIRouter(tags=["reviews"])

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
)


@router.post("/recipes/{recipe_id}/reviews")
def create_review_action(
    request: Request,
    recipe_id: int,
    rating: int = Form(...),
    text: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        create_review(
            db,
            recipe_id=recipe_id,
            user_id=user.id,
            rating=rating,
            text=text or None,
        )
        response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
        set_flash(response, "Review submitted successfully!", "success")
        return response
    except ValueError as exc:
        response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
        set_flash(response, str(exc), "error")
        return response


@router.post("/recipes/{recipe_id}/reviews/{review_id}/edit")
def edit_review_action(
    request: Request,
    recipe_id: int,
    review_id: int,
    rating: int = Form(...),
    text: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    review = db.execute(
        select(Review).where(Review.id == review_id)
    ).scalar_one_or_none()
    if review is None:
        raise HTTPException(status_code=404, detail="Review not found")

    if review.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to edit this review")

    try:
        update_review(db, review_id=review_id, rating=rating, text=text or None)
        response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
        set_flash(response, "Review updated successfully!", "success")
        return response
    except ValueError as exc:
        response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
        set_flash(response, str(exc), "error")
        return response


@router.post("/recipes/{recipe_id}/reviews/{review_id}/delete")
def delete_review_action(
    request: Request,
    recipe_id: int,
    review_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    review = db.execute(
        select(Review).where(Review.id == review_id)
    ).scalar_one_or_none()
    if review is None:
        raise HTTPException(status_code=404, detail="Review not found")

    if review.user_id != user.id and user.role != "admin":
        raise HTTPException(status_code=403, detail="Not authorized to delete this review")

    delete_review(db, review_id)
    response = RedirectResponse(url=f"/recipes/{recipe_id}", status_code=303)
    set_flash(response, "Review deleted successfully.", "success")
    return response
