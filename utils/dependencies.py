from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from utils.security import verify_token


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    token = request.cookies.get("access_token")
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    payload = verify_token(token)
    if payload is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_id_str = payload.get("sub")
    if user_id_str is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    user_id = int(user_id_str)
    stmt = select(User).where(User.id == user_id)
    user = db.execute(stmt).scalars().first()
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    return user


get_current_active_user = get_current_user


def get_admin_user(
    user: User = Depends(get_current_user),
) -> User:
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return user


def optional_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User | None:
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
        stmt = select(User).where(User.id == user_id)
        user = db.execute(stmt).scalars().first()
        return user
    except Exception:
        return None
