import math
import os

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from config import settings
from database import get_db
from services.auth_service import authenticate_user, register_user
from utils.dependencies import optional_current_user
from utils.flash import get_flash, set_flash
from utils.security import create_access_token
from models.user import User

router = APIRouter(tags=["auth"])

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "templates")
)


@router.get("/register")
def register_page(
    request: Request,
    user: User | None = Depends(optional_current_user),
):
    if user is not None:
        return RedirectResponse(url="/recipes", status_code=303)
    flash = get_flash(request)
    return templates.TemplateResponse(request, "auth/register.html", context={
        "user": user,
        "flash": flash,
    })


@router.post("/register")
def register_action(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    display_name: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    if password != confirm_password:
        response = RedirectResponse(url="/register", status_code=303)
        set_flash(response, "Passwords do not match", "error")
        return response

    try:
        register_user(db, username, email, display_name, password)
    except ValueError as exc:
        response = RedirectResponse(url="/register", status_code=303)
        set_flash(response, str(exc), "error")
        return response

    response = RedirectResponse(url="/login", status_code=303)
    set_flash(response, "Registration successful! Please log in.", "success")
    return response


@router.get("/login")
def login_page(
    request: Request,
    user: User | None = Depends(optional_current_user),
):
    if user is not None:
        return RedirectResponse(url="/recipes", status_code=303)
    flash = get_flash(request)
    return templates.TemplateResponse(request, "auth/login.html", context={
        "user": user,
        "flash": flash,
    })


@router.post("/login")
def login_action(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = authenticate_user(db, username, password)
    if user is None:
        response = RedirectResponse(url="/login", status_code=303)
        set_flash(response, "Invalid username or password", "error")
        return response

    token = create_access_token(data={"sub": str(user.id)})
    response = RedirectResponse(url="/recipes", status_code=303)
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        samesite="strict",
        path="/",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
    set_flash(response, "Welcome back!", "success")
    return response


@router.get("/logout")
def logout_action(request: Request):
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="access_token", path="/")
    set_flash(response, "You have been logged out.", "info")
    return response
