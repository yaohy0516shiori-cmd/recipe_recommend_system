# Problem: `vector_search.py` Import Hangs

## Affected File

```text
ml_python/app/search/vector_search.py
```

## Symptom

Running the search script appeared to produce no result:

```powershell
python -B -u ml_python/scripts/search_recipe.py --query "quick chicken rice dinner" --top-k 5
```

Debug output showed that execution stopped before entering the actual search logic.

This command:

```powershell
python -B -u -c "import sys; sys.path.insert(0, 'ml_python'); print('before vector_search module', flush=True); import app.search.vector_search as vs; print('after vector_search module', vs.__file__, flush=True)"
```

only printed:

```text
before vector_search module
```

So the problem happened while importing:

```python
app.search.vector_search
```

The query had not yet been vectorized, and the database query had not started.

## Confirmed Non-Issues

The following checks passed:

```text
app package path was correct
app.db.postgre imported successfully
app.search.embedder imported successfully
SentenceTransformer imported successfully
PostgreSQL had recipe rows
PostgreSQL had recipe_embeddings rows
recipe_embeddings joined recipes correctly
embedding <=> embedding returned 0
```

This means the issue was not:

- missing PostgreSQL data;
- wrong Docker port;
- missing `psycopg`;
- missing `pgvector`;
- missing `sentence_transformers`;
- incorrect `app` import path;
- empty embeddings table.

## Root Cause

`vector_search.py` originally imported both database and ML dependencies at module import time:

```python
from app.db.postgre import get_connection
from app.search.embedder import RecipeEmbedder, MODEL_NAME
```

The database side imports:

```text
psycopg
pgvector.psycopg
```

The ML side imports:

```text
sentence_transformers
transformers
torch
numpy
```

These packages include native extensions and may initialize DLLs, BLAS/MKL/OpenMP runtimes, CUDA/PyTorch components, tokenizer libraries, or database adapters during import.

In this local Conda/PyTorch environment, importing database-related native modules and then importing PyTorch/SentenceTransformer through the same module import chain caused the import of `vector_search.py` to hang.

The important lesson:

```text
The script was not stuck in query vectorization or SQL search.
It was stuck while importing vector_search.py.
```

## Why Lazy Loading Fixes It

Heavy resources should not be initialized at module import time.

The fix was to move heavy imports and initialization into the method that actually needs them.

Instead of loading the embedding model when `vector_search.py` is imported, the model is loaded lazily when `search()` is called.

This changes the flow from:

```text
import vector_search.py
    -> import database driver
    -> import embedding model stack
    -> possibly hang before script starts
```

to:

```text
import vector_search.py
    -> lightweight import only

create RecipeVectorSearch
    -> no model loading yet

call search()
    -> import embedder
    -> load embedding model
    -> encode query
    -> import/connect database
    -> execute SQL
```

This also makes debugging much clearer because each phase can print progress independently.

## Recommended Structure

`vector_search.py` should keep top-level imports lightweight.

Recommended pattern:

```python
class RecipeVectorSearch:
    def __init__(self):
        self.embedder = None
        self.model_name = None

    def _get_embedder(self):
        if self.embedder is None:
            from app.search.embedder import RecipeEmbedder, MODEL_NAME

            self.model_name = MODEL_NAME
            self.embedder = RecipeEmbedder(MODEL_NAME)

        return self.embedder

    def search(self, query: str, top_k: int = 10) -> list[dict]:
        embedder = self._get_embedder()
        query_vector = embedder.encode_query(query).tolist()

        from app.db.postgre import get_connection

        conn = get_connection()
        try:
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
                return [dict(zip(columns, row)) for row in cur.fetchall()]
        finally:
            conn.close()
```

## Debugging Checklist

If this happens again, check import stages separately:

```powershell
python -B -u -c "import sys; sys.path.insert(0, 'ml_python'); print('before postgre'); import app.db.postgre; print('after postgre')"
```

```powershell
python -B -u -c "import sys; sys.path.insert(0, 'ml_python'); print('before embedder'); import app.search.embedder; print('after embedder')"
```

```powershell
python -B -u -c "print('before SentenceTransformer import'); from sentence_transformers import SentenceTransformer; print('after SentenceTransformer import')"
```

```powershell
python -B -u -c "import sys; sys.path.insert(0, 'ml_python'); print('before vector_search module'); import app.search.vector_search as vs; print('after vector_search module', vs.__file__)"
```

Then test object construction:

```powershell
python -B -u -c "import sys; sys.path.insert(0, 'ml_python'); import app.search.vector_search as vs; print('before init'); s=vs.RecipeVectorSearch(); print('after init')"
```

And finally test the full script:

```powershell
python -B -u ml_python/scripts/search_recipe.py --query "quick chicken rice dinner" --top-k 5
```

## Design Rule

Avoid heavy top-level imports in service modules.

Keep module import lightweight. Lazy-load:

- ML models;
- database connections;
- GPU/CUDA initialization;
- large tokenizers;
- external service clients.

For future API service code, the final design should be:

```text
Application startup:
    load model once
    create database pool once

Each request:
    reuse model
    borrow database connection from pool
    execute search
```

For CLI/debug scripts, lazy loading is safer and easier to debug.
