from ml_python.embedding.e5_embedder import E5Embedder
from backend_py.coreengine.repositories.search_repository import PostgresSearchRepository
from backend_py.coreengine.repositories.user_repository import PostgresUserRepository
from backend_py.coreengine.basemodel.usermodel import UserEventModel

class SearchService:
    def __init__(
        self,
        db_pool,
        search_repo: PostgresSearchRepository | None = None,
        embedder: E5Embedder | None = None,
        event_repo: PostgresUserRepository | None = None,
    ):
        self.search_repo = search_repo or PostgresSearchRepository(db_pool=db_pool)
        self.embedder = embedder or E5Embedder()
        self.event_repo = event_repo or PostgresUserRepository(db_pool=db_pool)

    def search(self, query: str, top_k: int = 10, user_id: int = None) -> list[dict]:
        raw_query=query
        query_vector=self.embedder.encode_query(query)
        results=self.search_repo.search_by_vector(query_vector, self.embedder.model_name, top_k)

        if user_id:
            model=UserEventModel(
                user_id=user_id, 
                recipe_id=results[0]["id"] if results else None, 
                event_type="search", 
                query=raw_query, 
                metadata={"query": raw_query,"top_k": top_k})
            self.event_repo.record_user_event(model)
        return results
