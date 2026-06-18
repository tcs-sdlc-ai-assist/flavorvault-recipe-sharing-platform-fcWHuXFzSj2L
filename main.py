import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select

from config import settings
from database import Base, SessionLocal, engine
from models.user import User
from routers import (
    admin_router,
    auth_router,
    profile_router,
    recipes_router,
    reviews_router,
)
from seed import seed_data
from utils.flash import clear_flash, get_flash
from utils.security import verify_token


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_data(db)
    finally:
        db.close()
    yield


app = FastAPI(title="FlavorVault", lifespan=lifespan)

_base_dir = os.path.dirname(os.path.abspath(__file__))

app.mount(
    "/static",
    StaticFiles(directory=os.path.join(_base_dir, "static")),
    name="static",
)

templates = Jinja2Templates(directory=os.path.join(_base_dir, "templates"))

app.include_router(auth_router)
app.include_router(recipes_router)
app.include_router(reviews_router)
app.include_router(profile_router)
app.include_router(admin_router)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def root():
    return RedirectResponse(url="/recipes", status_code=302)


def _get_user_from_request(request: Request) -> User | None:
    try:
        token = request.cookies.get("access_token")
        if not token:
            return None
        payload = verify_token(token)
        if payload is None:
            return None
        user_id_str = payload.get("sub")
        if user_id_str is None:
            return None
        user_id = int(user_id_str)
        db = SessionLocal()
        try:
            user = db.execute(
                select(User).where(User.id == user_id)
            ).scalars().first()
            return user
        finally:
            db.close()
    except Exception:
        return None


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception):
    user = _get_user_from_request(request)
    flash = get_flash(request)
    response = templates.TemplateResponse(
        request,
        "404.html",
        context={"user": user, "flash": flash},
        status_code=404,
    )
    if flash:
        clear_flash(response)
    return response


@app.exception_handler(500)
async def internal_error_handler(request: Request, exc: Exception):
    user = _get_user_from_request(request)
    flash = get_flash(request)
    response = templates.TemplateResponse(
        request,
        "500.html",
        context={"user": user, "flash": flash},
        status_code=500,
    )
    if flash:
        clear_flash(response)
    return response


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
