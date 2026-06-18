from services.auth_service import authenticate_user, register_user
from services.recipe_service import (
    create_recipe,
    delete_recipe,
    get_recipe,
    get_recipe_stats,
    list_recipes,
    toggle_favorite,
    update_recipe,
)
from services.review_service import (
    create_review,
    delete_review,
    get_reviews_for_recipe,
    update_review,
)
from services.tag_service import create_tag, delete_tag, get_all_tags, update_tag
from services.profile_service import (
    change_password,
    get_user_favorites,
    get_user_profile,
    get_user_recipes,
    update_profile,
)
from services.admin_service import (
    delete_user,
    get_all_users,
    get_dashboard_stats,
    get_recent_reviews,
)

__all__ = [
    "register_user",
    "authenticate_user",
    "create_recipe",
    "get_recipe",
    "list_recipes",
    "update_recipe",
    "delete_recipe",
    "toggle_favorite",
    "get_recipe_stats",
    "create_review",
    "update_review",
    "delete_review",
    "get_reviews_for_recipe",
    "get_all_tags",
    "create_tag",
    "update_tag",
    "delete_tag",
    "get_user_profile",
    "update_profile",
    "change_password",
    "get_user_favorites",
    "get_user_recipes",
    "get_dashboard_stats",
    "get_all_users",
    "delete_user",
    "get_recent_reviews",
]
