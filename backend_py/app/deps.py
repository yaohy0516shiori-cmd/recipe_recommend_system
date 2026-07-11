from fastapi import Request

from backend_py.coreengine.repositories.search_repository import PostgresSearchRepository
from backend_py.coreengine.repositories.user_repository import PostgresUserRepository
from backend_py.coreengine.services.search_service import SearchService
from backend_py.coreengine.services.recipe_service import RecipeService
from backend_py.coreengine.repositories.recipe_repository import PostgresRecipeRepository
from ml_python.embedding.e5_embedder import E5Embedder
from psycopg_pool import ConnectionPool

# 依赖集中，缓存依赖，避免重复创建实例
def get_embedder(request: Request) -> E5Embedder:
    return request.app.state.embedder

def get_db_pool(request: Request) -> ConnectionPool:
    return request.app.state.db_pool

# 缓存搜索服务实例
def get_search_service(request: Request) -> SearchService:
    return SearchService(
        search_repo=PostgresSearchRepository(db_pool=get_db_pool(request)),
        embedder=get_embedder(request),
        event_repo=PostgresUserRepository(db_pool=get_db_pool(request)),
    )

# 缓存recipe服务实例
def get_recipe_service(request: Request) -> RecipeService:
    return RecipeService(
        recipe_repo=PostgresRecipeRepository(db_pool=get_db_pool(request)),
        embedder=get_embedder(request),
    )