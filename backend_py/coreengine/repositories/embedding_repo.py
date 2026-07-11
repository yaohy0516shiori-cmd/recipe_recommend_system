from backend_py.coreengine.repositories.base_repository import EmbeddingRepository
from backend_py.coreengine.db.postgre import get_connection

class PostgresEmbeddingRepository(EmbeddingRepository):
    def __init__(self, db_pool):
        self.db_pool = db_pool

    def insert_recipe_embedding(self, recipe_id: int, model_name: str, content_hash: str,embedding: list[float]):
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO 
                    recipe_embeddings 
                    (recipe_id, model_name, content_hash, embedding) 
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (recipe_id) DO UPDATE SET
                    model_name = EXCLUDED.model_name,
                    content_hash = EXCLUDED.content_hash,
                    embedding = EXCLUDED.embedding
                    """, 
                    (recipe_id, model_name, content_hash, embedding)
                    )
                conn.commit()
                return recipe_id