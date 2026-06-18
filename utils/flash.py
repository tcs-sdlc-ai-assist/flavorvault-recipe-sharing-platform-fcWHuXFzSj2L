import json

from fastapi import Request, Response


def set_flash(response: Response, message: str, category: str = "info") -> None:
    value = json.dumps({"message": message, "category": category})
    response.set_cookie(
        key="flash_message",
        value=value,
        httponly=False,
        max_age=10,
        samesite="strict",
        path="/",
    )


def get_flash(request: Request) -> dict | None:
    raw = request.cookies.get("flash_message")
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, ValueError):
        return None


def clear_flash(response: Response) -> None:
    response.delete_cookie(key="flash_message", path="/")
