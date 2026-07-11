from pathlib import Path
import pandas as pd

from backend_py.coreengine.db.postgre import get_connection
from backend_py.coreengine.repositories.base_repository import RecipeRepository
from backend_py.coreengine.basemodel.recipemodel import RecipeModel
from ml_python.search.recipe_text import build_recipe_search_text, content_hash
from ml_python.embedding.e5_embedder import E5Embedder, MODEL_NAME

NUMERIC_COLUMNS = {
    "rating",
    "calories",
    "carbohydrates_g",
    "fat_g",
    "protein_g",
}
INTERGER_COLUMNS={
    "rating_count",
    "review_count",
}

RECIPE_COLUMNS = (
    "title",
    "url",
    "category",
    "author",
    "description",
    "rating",
    "rating_count",
    "review_count",
    "ingredients",
    "directions",
    "prep_time",
    "cook_time",
    "total_time",
    "servings",
    "yields",
    "calories",
    "carbohydrates_g",
    "fat_g",
    "protein_g",
    "instructions_list",
    "image",
)

def to_float(value):
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return None


def to_int(value):
    if value == "":
        return None
    try:
        return int(float(value))
    except ValueError:
        return None

class PostgresRecipeRepository(RecipeRepository):
    def __init__(self, db_pool):
        self.db_pool = db_pool
        self.recipe_model = RecipeModel()
        
    def to_recipe_model(self, data: dict) -> RecipeModel:
        self.recipe_model.id = data.get("id")
        self.recipe_model.title = data.get("title")
        self.recipe_model.ingredients = data.get("ingredients")
        self.recipe_model.url = data.get("url")
        self.recipe_model.category = data.get("category")
        self.recipe_model.author = data.get("author")
        self.recipe_model.description = data.get("description")
        self.recipe_model.rating = data.get("rating")
        self.recipe_model.rating_count = data.get("rating_count")
        self.recipe_model.review_count = data.get("review_count")
        self.recipe_model.directions = data.get("directions")
        self.recipe_model.prep_time = data.get("prep_time")
        self.recipe_model.cook_time = data.get("cook_time")
        self.recipe_model.total_time = data.get("total_time")
        self.recipe_model.servings = data.get("servings")
        self.recipe_model.yields = data.get("yields")
        self.recipe_model.calories = data.get("calories")
        self.recipe_model.carbohydrates_g = data.get("carbohydrates_g")
        self.recipe_model.fat_g = data.get("fat_g")
        self.recipe_model.protein_g = data.get("protein_g")
        self.recipe_model.instructions_list = data.get("instructions_list")
        self.recipe_model.image = data.get("image")
        self.recipe_model.created_at = data.get("created_at")
        self.recipe_model.updated_at = data.get("updated_at")
        return self.recipe_model

    def to_recipe_dict(self, recipe_model: RecipeModel) -> dict:
        return {
            "id": recipe_model.id,
            "title": recipe_model.title,
            "ingredients": recipe_model.ingredients,
            "url": recipe_model.url,
            "category": recipe_model.category,
            "author": recipe_model.author,
            "description": recipe_model.description,
            "rating": recipe_model.rating,
            "rating_count": recipe_model.rating_count,
            "review_count": recipe_model.review_count,
            "directions": recipe_model.directions,
            "prep_time": recipe_model.prep_time,
            "cook_time": recipe_model.cook_time,
            "total_time": recipe_model.total_time,
            "servings": recipe_model.servings,
            "yields": recipe_model.yields,
            "calories": recipe_model.calories,
            "carbohydrates_g": recipe_model.carbohydrates_g,
            "fat_g": recipe_model.fat_g,
            "protein_g": recipe_model.protein_g,
            "instructions_list": recipe_model.instructions_list,
            "image": recipe_model.image,
            "created_at": recipe_model.created_at,
            "updated_at": recipe_model.updated_at,
        }
    
    # not used anymore, initial data is already imported
    def import_clean_recipe(self, csv_path: Path):
        """Import recipe_utf8_sig.csv into PostgreSQL.

        Design flow:
        1. Read CSV with utf-8-sig.
        2. Keep original recipe text fields in PostgreSQL.
        3. Convert only real numeric fields.
        4. Later embedding script reads from PostgreSQL, not directly from CSV.
        """
        df=pd.read_csv(csv_path,encoding="utf-8-sig",dtype=str,keep_default_na=False)
        conn = get_connection()
        try:
            with conn:
                with conn.cursor() as cur:
                    for _, row in df.iterrows():
                        data = row.to_dict()

                        for column in NUMERIC_COLUMNS:
                            data[column] = to_float(data.get(column, ""))
                        for column in INTERGER_COLUMNS:
                            data[column] = to_int(data.get(column, ""))

                        self._insert_recipe(cur, data)
        finally:
            conn.close()

    def get_recipe_by_id(self, recipe_id: int):
        conn = get_connection()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM recipes WHERE id = %s", (recipe_id,))
                row = cur.fetchone()
                if row is None:
                    return None
                columns = [desc.name for desc in cur.description]
                return dict(zip(columns, row))
        finally:
            conn.close()

    def upload_recipe(self, recipe: dict):
        conn = get_connection()
        try:
            with conn:
                with conn.cursor() as cur:
                    return self._insert_recipe(cur, recipe)
        finally:
            conn.close()

    def _insert_recipe(self, cur, recipe: dict):
        data = {column: recipe.get(column) for column in RECIPE_COLUMNS}
        cur.execute(
            """
            INSERT INTO recipes (
                title, url, category, author, description,
                rating, rating_count, review_count,
                ingredients, directions,
                prep_time, cook_time, total_time,
                servings, yields,
                calories, carbohydrates_g, fat_g, protein_g,
                instructions_list, image
            )
            VALUES (
                %(title)s, %(url)s, %(category)s, %(author)s,
                %(description)s, %(rating)s, %(rating_count)s,
                %(review_count)s, %(ingredients)s, %(directions)s,
                %(prep_time)s, %(cook_time)s, %(total_time)s,
                %(servings)s, %(yields)s, %(calories)s,
                %(carbohydrates_g)s, %(fat_g)s, %(protein_g)s,
                %(instructions_list)s, %(image)s
            )
            ON CONFLICT DO NOTHING
            RETURNING
                id, title, url, category, author, description,
                rating, rating_count, review_count,
                ingredients, directions,
                prep_time, cook_time, total_time,
                servings, yields,
                calories, carbohydrates_g, fat_g, protein_g,
                instructions_list, image,
                created_at, updated_at
            """,
            data,
        )
        row = cur.fetchone()
        columns = [desc.name for desc in cur.description]
        
        return dict(zip(columns, row)) if row else None
    
    def build_recipe_embedding(self, recipe_id: int):
        recipe=self.get_recipe_by_id(recipe_id)
        text=build_recipe_search_text(recipe)
        hashes=content_hash(text)
        vector=E5Embedder().encode_passages([text])[0]
        return {
            "id":recipe_id,
            "title":recipe["title"],
            "model_name":MODEL_NAME,
            "hashes":hashes,
            "vector":vector
            }
                
