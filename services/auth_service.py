from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User
from utils.security import hash_password, verify_password


def register_user(
    db: Session,
    username: str,
    email: str,
    display_name: str,
    password: str,
) -> User:
    existing_username = db.execute(
        select(User).where(User.username == username)
    ).scalar_one_or_none()
    if existing_username is not None:
        raise ValueError("Username is already taken")

    existing_email = db.execute(
        select(User).where(User.email == email)
    ).scalar_one_or_none()
    if existing_email is not None:
        raise ValueError("Email is already taken")

    user = User(
        username=username,
        email=email,
        display_name=display_name,
        password_hash=hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def authenticate_user(db: Session, username: str, password: str) -> User | None:
    user = db.execute(
        select(User).where(User.username == username)
    ).scalar_one_or_none()
    if user is None:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user
