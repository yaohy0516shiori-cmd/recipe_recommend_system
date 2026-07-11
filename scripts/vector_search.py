class RecipeVectorSearch:
    def __init__(self):
        self.embedder = None
        self.model_name = None

    def _get_embedder(self):
        if self.embedder is None:
            from ml_python.embedding.e5_embedder import E5Embedder, MODEL_NAME

            self.model_name = MODEL_NAME
            self.embedder = E5Embedder(MODEL_NAME)
        return self.embedder

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        embedder = self._get_embedder()
        query_vector = embedder.encode_query(query)
        from backend_py.coreengine.db.postgre import get_connection
        conn = get_connection()

        with conn.cursor() as cur:
            cur.execute("SET ivfflat.probes = 10")

            cur.execute(
                """
                SELECT
                    r.id,
                    r.title,
                    r.category,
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
                    r.protein_g,
                    r.fat_g,
                    r.carbohydrates_g,
                    r.url,
                    r.image,
                    1 - (e.embedding <=> %s::vector) AS similarity
                FROM recipe_embeddings e
                JOIN recipes r ON r.id = e.recipe_id
                WHERE e.model_name = %s
                ORDER BY e.embedding <=> %s::vector
                LIMIT %s
                """,
                (
                    query_vector,
                    self.model_name,
                    query_vector,
                    top_k,
                ),
            )

            columns = [desc.name for desc in cur.description]
            rows = [dict(zip(columns, row)) for row in cur.fetchall()]

        conn.close()
        return rows

    """
    Search recipes by multilingual semantic similarity.
    Important design idea:
    - The vector table does not replace the recipe table.
    - recipe_embeddings stores recipe_id + embedding.
    - Search finds nearest recipe_id values.
    - JOIN recipes returns the real recipe data.
    """
