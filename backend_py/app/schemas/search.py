from pydantic import BaseModel
class SearchRequest(BaseModel):
    query: str
    top_k: int = 10
    user_id: int | None = None

class SearchResponse(BaseModel):
    id: int
    title: str
    description: str
    ingredients: str
    directions: str
    rating: float
    rating_count: int
    review_count: int
    prep_time: str | None = None
    cook_time: str | None = None
    total_time: str | None = None
    calories: float | None = None
    carbohydrates_g: float | None = None
    fat_g: float | None = None
    protein_g: float | None = None
    instructions_list: str | None = None
    url: str | None = None
    image: str | None = None