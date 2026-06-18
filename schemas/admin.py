from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_recipes: int
    total_users: int
    total_reviews: int
    recipes_this_week: int
