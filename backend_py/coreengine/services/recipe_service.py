from backend_py.coreengine.repositories.recipe_repository import PostgresRecipeRepository
from backend_py.coreengine.repositories.embedding_repo import PostgresEmbeddingRepository
from ml_python.embedding.e5_embedder import MODEL_NAME
from ml_python.embedding.e5_embedder import E5Embedder

class RecipeService:
    def __init__(self, repository: PostgresRecipeRepository, db_pool, embedder: E5Embedder):
        self.recipe_repo = repository
        self.embedding_repo = PostgresEmbeddingRepository(db_pool=db_pool)
        self.embedder = embedder or E5Embedder()

    def upload_recipe(self, recipe: dict):
        save=self.recipe_repo.upload_recipe(recipe)
        if save:
            self.build_recipe_embedding(save["id"])
            return save
        return Exception("Recipe has already existed")

    def get_recipe_by_id(self, recipe_id: int):
        return self.recipe_repo.get_recipe_by_id(recipe_id)

    def build_recipe_embedding(self, recipe_id: int):
        embedding=self.recipe_repo.build_recipe_embedding(recipe_id)
        self.embedding_repo.insert_recipe_embedding(embedding["id"], MODEL_NAME, embedding["hashes"], embedding["vector"])
        return embedding