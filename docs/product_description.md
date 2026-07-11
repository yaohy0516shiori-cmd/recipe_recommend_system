# Smart Recipe Recommendation Engine

## Product Scope

Smart Recipe Recommendation Engine is a backend-first recipe search and recommendation system. The first implementation phase focuses on clean recipe ingestion, multilingual semantic search, and a PostgreSQL-backed recipe database. Personalized recommendation, image-based ingredient detection, and user feedback learning are planned as later layers built on top of the search foundation.

The project is not just a keyword search demo. The long-term goal is to connect recipe data, vector retrieval, user accounts, feedback history, and computer vision into one modular web software backend.

## Current MVP Priority

The current priority is recipe search.

1. Clean the raw `recipe.csv` file and generate a normalized CSV file.
2. Import cleaned recipe records into PostgreSQL.
3. Generate multilingual text embeddings for each recipe.
4. Store embeddings in PostgreSQL with `pgvector`.
5. Search with natural language queries in multiple languages.
6. Return recipe records by joining vector search results back to PostgreSQL rows.

Personalization, ranking model training, and image detection should be added only after the search pipeline is stable.

## Target Workflow

```text
raw recipe.csv
    |
    v
clean CSV generation
    |
    v
PostgreSQL recipe table
    |
    v
embedding generation
    |
    v
PostgreSQL pgvector column / recipe_embeddings table
    |
    v
multilingual query embedding
    |
    v
vector nearest-neighbor search
    |
    v
recipe IDs
    |
    v
fetch full recipe rows from PostgreSQL
```

## Core Data Design

PostgreSQL is the source of truth for recipe data. The vector index should not be treated as the database itself. Vector search returns recipe IDs and scores; the backend then loads the full recipe records from PostgreSQL.

Recommended tables:

```text
recipes
  id
  title
  url
  category
  author
  description
  ingredients
  directions
  prep_time
  cook_time
  total_time
  servings
  calories
  protein_g
  fat_g
  carbohydrates_g
  image
  source
  created_at
  updated_at

recipe_embeddings
  recipe_id
  model_name
  content_hash
  embedding vector(n)
  created_at
```

This design allows the system to rebuild embeddings when the model changes without rewriting the original recipe table.

## Search Design

The first search layer is semantic vector search.

Input examples:

```text
quick chicken rice dinner
鸡肉 米饭 高蛋白 快手菜
recette rapide avec champignons
```

The query is encoded with a multilingual embedding model. PostgreSQL `pgvector` finds nearest recipe embeddings. The system then fetches the matched recipes by `recipe_id`.

Token splitting is not required for embedding search because the embedding model has its own tokenizer. Later, ingredient parsing can be added as a separate structured filter.

## Recommendation Design

Recommendation is a later layer over search.

```text
semantic search candidates
    |
    v
rule-based ranking
    |
    v
user feedback ranking
    |
    v
learning-to-rank model
```

The system should not train a personalized model until it has user behavior data such as clicks, saves, likes, skips, or ratings.

## User System and Web Software Requirements

When the system becomes a real web application, it should include:

- user registration and login;
- password hashing with Argon2 or bcrypt;
- JWT or secure session-based authentication;
- refresh-token or session rotation;
- role-based access control for admin operations;
- per-user data isolation for feedback, search history, saved recipes, and preferences;
- request validation and rate limiting;
- audit logs for sensitive actions;
- file upload validation for image detection;
- background jobs for slow ML tasks.

## Concurrency and Background Processing

The Rust backend should handle normal API concurrency with async runtime support.

Recommended backend stack:

```text
Rust
Axum
Tokio
SQLx
PostgreSQL
pgvector
Redis
```

Recommended background-processing approach:

```text
Redis queue or PostgreSQL-backed job table
```

Background jobs should be used for:

- large CSV imports;
- recipe embedding generation;
- embedding refresh after model changes;
- image detection tasks;
- batch feedback aggregation;
- future ranking model training.

## Technical Stack

### Backend API

```text
Rust
Axum
Tokio
Serde
SQLx
PostgreSQL
pgvector
Redis
Docker Compose
```

Rust handles:

- REST API;
- authentication and authorization;
- user/session management;
- database transactions;
- recipe search endpoints;
- feedback endpoints;
- job orchestration;
- communication with Python ML services.

### Machine Learning and Data Pipeline

```text
Python
pandas
ftfy
sentence-transformers
numpy
psycopg
pgvector
FastAPI optional
```

Python handles:

- CSV cleaning;
- recipe text normalization;
- multilingual embedding generation;
- batch import tools;
- model inference;
- future object detection and ranking model training.

### Database

```text
PostgreSQL
pgvector
```

PostgreSQL stores:

- raw and cleaned recipe records;
- embeddings;
- users;
- sessions or refresh tokens;
- search history;
- user feedback;
- saved recipes;
- recommendation events;
- background job status.

### Future Frontend

The first version may be backend-only, but a web frontend can later use:

```text
React or Next.js
TypeScript
Tailwind CSS
```

## Suggested Project Directory

```text
recipe/
  backend_rust/
    src/
      routes/
      services/
      models/
      db/
      auth/
      jobs/

  ml_python/
    app/
      data_cleaning/
      search/
      embeddings/
      detection/
      ranking/
    scripts/
      clean_recipes.py
      import_recipes.py
      build_recipe_embeddings.py

  data/
    recipes/
      recipe.csv
      recipe_clean.csv
    indexes/

  docs/
    product_description.md
    api_design.md
    system_architecture.md

  docker/
    docker-compose.yml
```

## MVP API Direction

Initial endpoints:

```text
POST /auth/register
POST /auth/login
POST /auth/logout
GET  /recipes/{id}
GET  /recipes/search?q=...
POST /feedback
```

Later endpoints:

```text
POST /detect
POST /recommend
GET  /users/me/preferences
POST /users/me/preferences
GET  /users/me/saved-recipes
```

## Project Goal

The project should be built in layers:

1. reliable cleaned recipe data;
2. PostgreSQL recipe storage;
3. multilingual vector search;
4. authenticated web backend;
5. user feedback collection;
6. personalized ranking;
7. image-based ingredient detection;
8. trained ranking models.

This order keeps the system practical and avoids training recommendation models before the required user behavior data exists.
