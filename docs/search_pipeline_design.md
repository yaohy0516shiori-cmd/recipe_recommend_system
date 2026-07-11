# Recipe Search Pipeline Design

## Goal

This document describes the first working module of the project: recipe semantic search.

The goal of this phase is not personalized recommendation yet. The goal is:

```text
recipe_utf8_sig.csv
    -> PostgreSQL recipes table
    -> recipe text embeddings
    -> PostgreSQL pgvector index
    -> multilingual vector search
    -> recipe records returned from PostgreSQL
```

The input dataset is:

```text
data/recipes/recipe_utf8_sig.csv
```

This file is already readable with `utf-8-sig`, so no extra CSV cleaning step is required for the current phase.

## Current Module Scope

The search module should support:

1. Import selected recipe fields from CSV into PostgreSQL.
2. Build searchable text from important recipe fields.
3. Encode recipe text into multilingual embeddings.
4. Store embeddings in PostgreSQL with `pgvector`.
5. Encode user search queries into embeddings.
6. Search nearest recipe embeddings.
7. Join matched `recipe_id` values back to the `recipes` table.
8. Return full recipe records plus similarity scores.

The search module should not handle:

- user login;
- user preference modeling;
- personalized ranking;
- feedback learning;
- CNN or YOLO image detection;
- training recommendation models.

Those are later modules.

## Required Fixes Before Running

The current files are close to the intended design, but several files need fixes before the module can run.

### 1. `backend_rust/migrations/001_recipe_search.sql`

Problems to fix:

- missing commas after `rating_count INTEGER` and `review_count INTEGER`;
- `TIMESTAMPZ` should be `TIMESTAMPTZ`;
- `IF NOT EXIST` should be `IF NOT EXISTS`;
- `USING ivfflat(embedding,vector_cosine_ops);` is invalid pgvector syntax;
- `WITH (lists=100);` cannot be a separate statement;
- `prep_time`, `cook_time`, `total_time`, `servings`, and `yields` should be `TEXT`, not `INTEGER`;
- the table should only keep fields used by the search MVP.

Recommended schema:

```sql
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS recipes (
    id BIGSERIAL PRIMARY KEY,

    title TEXT NOT NULL,
    url TEXT,
    category TEXT,
    author TEXT,
    description TEXT,

    rating DOUBLE PRECISION,
    rating_count INTEGER,
    review_count INTEGER,

    ingredients TEXT NOT NULL,
    directions TEXT,
    instructions_list TEXT,

    prep_time TEXT,
    cook_time TEXT,
    total_time TEXT,
    servings TEXT,
    yields TEXT,

    calories DOUBLE PRECISION,
    carbohydrates_g DOUBLE PRECISION,
    fat_g DOUBLE PRECISION,
    protein_g DOUBLE PRECISION,

    image TEXT,

    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS recipe_embeddings (
    recipe_id BIGINT PRIMARY KEY REFERENCES recipes(id) ON DELETE CASCADE,
    model_name TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    embedding vector(384) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_recipe_embeddings_vector
ON recipe_embeddings
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

CREATE INDEX IF NOT EXISTS idx_recipes_title
ON recipes (title);
```

### 2. `ml_python/requirements.txt`

Current file is missing database dependencies.

Recommended contents:

```txt
sentence-transformers
numpy
tqdm
ftfy
pandas
python-dotenv
psycopg[binary]
pgvector
```

### 3. `ml_python/app/db/postgre.py`

Problems to fix:

- imports `psycopg2` but uses `psycopg.connect`;
- database URL environment variable should be consistent;
- comment currently has mojibake.

Recommended role:

```text
Create PostgreSQL connection and register pgvector adapter.
```

Required function:

```python
get_connection() -> psycopg.Connection
```

### 4. `ml_python/scripts/import_clean_recipe.py`

This script should be renamed mentally as CSV import, not cleaning. The data file is already readable.

Problems to fix:

- `Path(__file__).resolve().parent[1]` should be `Path(__file__).resolve().parents[1]`;
- `df.iterrows` should be `df.iterrows()`;
- `instrctions_list` should be `instructions_list`;
- `prep_time`, `cook_time`, `total_time`, `servings`, and `yields` should stay as text;
- only numeric fields should be converted to numbers;
- script should read `data/recipes/recipe_utf8_sig.csv`.

Recommended role:

```text
Read selected CSV columns and insert them into the recipes table.
```

Required function:

```python
import_recipe_csv(csv_path: str | Path) -> None
```

### 5. `ml_python/app/search/recipe_text.py`

Problem to fix:

```python
return hashlib.sha256(text.encode("utf-8")).hexdigest
```

should be:

```python
return hashlib.sha256(text.encode("utf-8")).hexdigest()
```

Recommended role:

```text
Convert a recipe database row into one text block for embedding.
```

Required functions:

```python
build_recipe_search_text(recipe: dict) -> str
content_hash(text: str) -> str
```

### 6. `ml_python/scripts/build_recipe_embedding.py`

Problems to fix:

- uses `hashes` in SQL parameters instead of current loop variable;
- should insert `text_hash`, not the full list of hashes;
- SQL limit construction should not concatenate raw text without spacing;
- should use parameterized `LIMIT`;
- comments should explain that embeddings are generated from PostgreSQL rows, not directly from CSV.

Recommended role:

```text
Fetch recipes from PostgreSQL, build embedding text, encode text, and upsert recipe embeddings.
```

Required functions:

```python
fetch_recipes(conn, limit: int | None = None) -> list[dict]
build_embeddings(limit: int | None = None) -> None
```

### 7. `ml_python/app/search/vector_search.py`

Current design is correct, but comments should be clearer.

Recommended role:

```text
Encode user query, search recipe_embeddings, join recipes, and return matched recipes.
```

Required class:

```python
class RecipeVectorSearch:
    search(query: str, top_k: int = 10) -> list[dict]
```

### 8. `ml_python/scripts/search_recipe.py`

Current structure is fine.

Recommended role:

```text
CLI wrapper for RecipeVectorSearch.
```

Required command:

```powershell
python ml_python/scripts/search_recipe.py --query "quick chicken rice dinner" --top-k 5
```

## Minimal Project Structure For This Phase

Only these files are needed for the recipe search phase:

```text
backend_rust/
  migrations/
    001_recipe_search.sql

ml_python/
  requirements.txt
  app/
    db/
      postgre.py
    search/
      embedder.py
      recipe_text.py
      vector_search.py
  scripts/
    import_clean_recipe.py
    build_recipe_embedding.py
    search_recipe.py

data/
  recipes/
    recipe_utf8_sig.csv
```

The following directories may remain empty for now:

```text
ml_python/app/ranking/
ml_python/app/personalization/
ml_python/app/recommendation/
ml_python/app/retrieval/
ml_python/app/version/
```

They should not be used until semantic search is stable.

## Functional Design

### Function 1: Import Recipes

Input:

```text
data/recipes/recipe_utf8_sig.csv
```

Output:

```text
PostgreSQL recipes table
```

Fields used:

```text
title
url
category
author
description
rating
rating_count
review_count
ingredients
directions
instructions_list
prep_time
cook_time
total_time
servings
yields
calories
carbohydrates_g
fat_g
protein_g
image
```

Why not import every CSV column?

The CSV contains many detailed nutrition fields. The search MVP does not need all of them. Importing fewer columns keeps the schema easier to debug.

### Function 2: Build Recipe Search Text

Input:

```python
recipe: dict
```

Output:

```python
str
```

Example:

```text
title: Gourmet Mushroom Risotto
category: main-dish
description: Authentic Italian-style risotto...
ingredients: 6 cups chicken broth ; 1 pound mushrooms ...
directions: In a saucepan, warm the broth...
cook_time: 30 mins
protein_g: 11.3
```

Reason:

Embedding models work better when the text includes meaningful context. Field labels help preserve structure without requiring manual token splitting.

### Function 3: Encode Recipes

Input:

```python
list[str]
```

Output:

```python
numpy.ndarray
```

Model:

```text
intfloat/multilingual-e5-small
```

Embedding dimension:

```text
384
```

Important prefix:

```text
passage: ...
```

Reason:

E5 models were trained with `query:` and `passage:` prefixes. Using the correct prefix improves retrieval quality.

### Function 4: Store Embeddings

Input:

```text
recipe_id
model_name
content_hash
embedding
```

Output:

```text
recipe_embeddings table
```

Reason:

The vector table should store only the vector representation and recipe ID. Full recipe data stays in the `recipes` table.

### Function 5: Search

Input:

```text
user query
```

Examples:

```text
quick chicken rice dinner
鸡肉 米饭 高蛋白 快手菜
```

Process:

```text
query
  -> query embedding
  -> nearest vectors in recipe_embeddings
  -> recipe_id
  -> join recipes table
  -> return recipe rows
```

SQL concept:

```sql
SELECT r.*, 1 - (e.embedding <=> query_vector) AS similarity
FROM recipe_embeddings e
JOIN recipes r ON r.id = e.recipe_id
ORDER BY e.embedding <=> query_vector
LIMIT top_k;
```

## Class And Function Design

### `get_connection`

Location:

```text
ml_python/app/db/postgre.py
```

Purpose:

```text
Create PostgreSQL connection and register pgvector.
```

Signature:

```python
def get_connection()
```

Used by:

```text
import_clean_recipe.py
build_recipe_embedding.py
vector_search.py
```

### `RecipeEmbedder`

Location:

```text
ml_python/app/search/embedder.py
```

Purpose:

```text
Wrap multilingual sentence-transformer model.
```

Methods:

```python
encode_passages(texts: list[str]) -> np.ndarray
encode_query(query: str) -> np.ndarray
```

### `build_recipe_search_text`

Location:

```text
ml_python/app/search/recipe_text.py
```

Purpose:

```text
Convert recipe row into embedding input text.
```

Signature:

```python
build_recipe_search_text(recipe: dict) -> str
```

### `content_hash`

Location:

```text
ml_python/app/search/recipe_text.py
```

Purpose:

```text
Detect whether recipe embedding source text changed.
```

Signature:

```python
content_hash(text: str) -> str
```

### `fetch_recipes`

Location:

```text
ml_python/scripts/build_recipe_embedding.py
```

Purpose:

```text
Load recipe rows from PostgreSQL for embedding generation.
```

Signature:

```python
fetch_recipes(conn, limit: int | None = None) -> list[dict]
```

### `build_embeddings`

Location:

```text
ml_python/scripts/build_recipe_embedding.py
```

Purpose:

```text
Generate and store recipe embeddings.
```

Signature:

```python
build_embeddings(limit: int | None = None) -> None
```

### `RecipeVectorSearch`

Location:

```text
ml_python/app/search/vector_search.py
```

Purpose:

```text
Search recipe vectors and return full recipe records.
```

Method:

```python
search(query: str, top_k: int = 10) -> list[dict]
```

## Reproducible Execution Flow

### Step 1: Install Dependencies

```powershell
pip install -r ml_python/requirements.txt
```

### Step 2: Start PostgreSQL With pgvector

The database must support:

```sql
CREATE EXTENSION vector;
```

### Step 3: Run Migration

Run:

```text
backend_rust/migrations/001_recipe_search.sql
```

This creates:

```text
recipes
recipe_embeddings
```

### Step 4: Import CSV

```powershell
python ml_python/scripts/import_clean_recipe.py --csv data/recipes/recipe_utf8_sig.csv
```

Expected result:

```text
recipes table contains recipe rows.
```

### Step 5: Build Embeddings For A Small Test

```powershell
python ml_python/scripts/build_recipe_embedding.py --limit 100
```

Expected result:

```text
recipe_embeddings table contains 100 vectors.
```

### Step 6: Search

```powershell
python ml_python/scripts/search_recipe.py --query "quick chicken rice dinner" --top-k 5
```

Chinese query test:

```powershell
python ml_python/scripts/search_recipe.py --query "鸡肉 米饭 高蛋白 快手菜" --top-k 5
```

Expected result:

```text
JSON list of recipes with similarity scores.
```

## What To Build After This

Only after the search pipeline works:

1. Add Rust API endpoint:

```text
GET /recipes/search?q=...&top_k=...
```

2. Add backend service that calls PostgreSQL vector search directly, or calls Python search service.
3. Add search history table.
4. Add user login and per-user search history.
5. Add feedback table.
6. Add ranking module.
7. Add image detection module.

## Mental Model

This module is the retrieval part of a future RAG or recommendation system.

It is not yet:

```text
personalized recommendation
```

It is:

```text
multilingual semantic recipe search
```

The vector index does not store the full recipe. It only helps find IDs.

```text
recipe_embeddings: recipe_id + vector
recipes: full recipe data
```

Search result flow:

```text
query vector
    -> nearest embedding rows
    -> recipe_id
    -> recipes table
    -> full recipe response
```
