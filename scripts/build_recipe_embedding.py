import argparse
import sys
from pathlib import Path
from tqdm import tqdm

PROJECT_DIR=Path(__file__).resolve().parents[1]
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0,str(PROJECT_DIR))

from backend_py.coreengine.db.postgre import get_connection
from ml_python.embedding.e5_embedder import E5Embedder,MODEL_NAME
from ml_python.search.recipe_text import build_recipe_search_text,content_hash

def fetch_recipes(conn,limit:int | None=None)->list[dict]:
    """Fetch recipes from PostgreSQL for embedding generation."""

    sql="""
    SELECT id, title, category, description, ingredients, directions, 
    prep_time, cook_time, total_time, 
    calories, protein_g, fat_g, carbohydrates_g
    FROM recipes
    ORDER BY id 
      """
    if limit is not None:
        sql += " LIMIT %s"
    with conn.cursor() as cur:
        if limit is not None:
            cur.execute(sql, (limit,))
        else:
            cur.execute(sql)
        columns=[desc.name for desc in cur.description]
        return [dict(zip(columns,row)) for row in cur.fetchall()]

def build_embeddings(limit:int | None=None):
    """Generate embeddings and store them in recipe_embeddings."""
    conn=get_connection()
    embedder=E5Embedder()
    recipes=fetch_recipes(conn,limit=limit)
    texts=[build_recipe_search_text(recipe) for recipe in recipes]
    hashes=[content_hash(text) for text in texts]

    vectors=embedder.encode_passages(texts)
    with conn:
        with conn.cursor() as cur:
            for recipe,vector,text_hash in tqdm(
                zip(recipes,vectors,hashes),
                total=len(recipes)):
                cur.execute(
                    """
                    INSERT INTO recipe_embeddings (
                        recipe_id, model_name, content_hash, embedding
                    )
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (recipe_id) 
                    DO UPDATE SET
                    model_name=EXCLUDED.model_name,
                    content_hash=EXCLUDED.content_hash,
                    embedding=EXCLUDED.embedding,
                    created_at=now()
                    """,
                    (recipe["id"],MODEL_NAME,text_hash,vector),
                )
    conn.close()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--limit",type=int,default=None,help="Limit the number of recipes to process")
    args=parser.parse_args()

    build_embeddings(limit=args.limit)

    print("Recipe embeddings built and stored in PostgreSQL.")

if __name__=="__main__":
    main()
