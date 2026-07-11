from datetime import datetime

from pydantic import BaseModel, Field


class RecipeCreate(BaseModel):
    title: str = Field(..., min_length=1)
    ingredients: str = Field(..., min_length=1)

    url: str | None = None
    category: str | None = None
    author: str | None = None
    description: str | None = None
    rating: float | None = None
    rating_count: int | None = None
    review_count: int | None = None
    directions: str | None = None
    prep_time: str | None = None
    cook_time: str | None = None
    total_time: str | None = None
    servings: str | None = None
    yields: str | None = None
    calories: float | None = None
    carbohydrates_g: float | None = None
    fat_g: float | None = None
    protein_g: float | None = None
    instructions_list: str | None = None
    image: str | None = None


class RecipeResponse(RecipeCreate):
    id: int
    created_at: datetime
    updated_at: datetime
