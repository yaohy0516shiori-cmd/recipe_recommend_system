from datetime import datetime

class RecipeModel:
    id: int
    title: str
    ingredients: str
    url: str | None = None
    category: str | None = None
    author: str | None = None
    description: str | None = None
    rating: float | None = None
    rating_count: int | None = None
    review_count: int | None = None
    directions: str
    prep_time: str 
    cook_time: str
    total_time: str | None = None
    servings: str | None = None
    yields: str | None = None
    calories: float | None = None
    carbohydrates_g: float | None = None
    fat_g: float | None = None
    protein_g: float | None = None
    instructions_list: str | None = None
    image: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None