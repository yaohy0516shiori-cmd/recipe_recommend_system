from fastapi import APIRouter, Depends, HTTPException

from backend_py.coreengine.repositories.recipe_repository import PostgresRecipeRepository
from backend_py.app.schemas.recipe import RecipeCreate, RecipeResponse
from backend_py.app.deps import get_recipe_service
from backend_py.coreengine.basemodel.recipemodel import RecipeModel

router = APIRouter(prefix="/recipes", tags=["recipes"])

recipe_repository = PostgresRecipeRepository()
def recipe_to_dict(recipe: RecipeModel) -> dict:
    return recipe_repository.to_recipe_dict(recipe)

@router.post("/upload", response_model=RecipeResponse)
def upload_recipe(payload: RecipeCreate, recipe_service=Depends(get_recipe_service)):
    try:
        recipe = recipe_service.upload_recipe(payload.model_dump(mode="json"))
        return recipe
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
