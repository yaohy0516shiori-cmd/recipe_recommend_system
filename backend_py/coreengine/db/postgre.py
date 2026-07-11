import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector
# postgre 环境用docker部署的，所以需要配置环境变量
# Load DATABASE_URL from .env.
# Example:
# DATABASE_URL=postgresql://postgres:postgres@localhost:5433/recipe
load_dotenv()
# print("DATABASE_URL:", os.getenv("DATABASE_URL"))
def get_connection():
    """Create one PostgreSQL connection.

    Design purpose:
    - PostgreSQL stores original recipe rows.
    - pgvector stores recipe embeddings.
    - Search first finds recipe_id from recipe_embeddings,
      then joins recipes to return full recipe data.
    """
    conn=psycopg.connect(
        os.getenv("DATABASE_URL","postgresql://postgres:postgres@localhost:5433/recipe")
    )
    # Register pgvector adapter so Python list / numpy vector can be sent
    # to PostgreSQL vector columns.
    register_vector(conn)
    return conn