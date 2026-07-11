from backend_py.coreengine.repositories.base_repository import SearchRepository
from backend_py.coreengine.db.postgre import get_connection

class PostgresSearchRepository(SearchRepository):
    def __init__(self, db_pool):
        self.db_pool = db_pool

    def search_by_vector(self, query_vector: list[float], model_name: str, top_k: int = 10) -> list[dict]:
        with self.db_pool.connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SET ivfflat.probes = 10") # delete this line when upload big data
                cur.execute("""
                SELECT r.id,
                    r.title,
                    r.description,
                    r.ingredients,
                    r.directions,
                    r.rating,
                    r.rating_count,
                    r.review_count,
                    r.prep_time,
                    r.cook_time,
                    r.total_time,
                    r.calories,
                    r.carbohydrates_g,
                    r.fat_g,
                    r.protein_g,
                    r.instructions_list,
                    r.url,
                    r.image,
                    1-(e.embedding <=> %s::vector) AS similarity
                FROM recipes r
                JOIN recipe_embeddings e ON r.id = e.recipe_id
                WHERE e.model_name = %s
                ORDER BY e.embedding <=> %s::vector
                LIMIT %s
                """,(query_vector, model_name, query_vector, top_k))
                columns = [desc.name for desc in cur.description]
                return [dict(zip(columns, row)) for row in cur.fetchall()]
   
   