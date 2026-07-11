CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS recipes (
    id BIGSERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT DEFAULT '',
    category TEXT DEFAULT '',
    author TEXT DEFAULT '',
    description TEXT DEFAULT '',
    rating DOUBLE PRECISION DEFAULT 0,
    rating_count INTEGER DEFAULT 0,
    review_count INTEGER DEFAULT 0,
    ingredients TEXT NOT NULL,
    directions TEXT,
    prep_time TEXT,
    cook_time TEXT,
    total_time TEXT,
    servings TEXT DEFAULT '',
    yields TEXT DEFAULT '',
    calories DOUBLE PRECISION,
    carbohydrates_g DOUBLE PRECISION,
    fat_g DOUBLE PRECISION,
    protein_g DOUBLE PRECISION,
    image TEXT DEFAULT '',
    instructions_list TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS recipe_embeddings (
    recipe_id BIGINT PRIMARY KEY REFERENCES recipes(id) ON DELETE CASCADE,

    -- Store the embedding model name because embeddings from different models
    -- are not comparable.
    model_name TEXT NOT NULL,

    -- Hash of the text used to produce this embedding.
    -- If recipe text changes, hash changes, then embedding should be rebuilt.
    content_hash TEXT NOT NULL,

    -- intfloat/multilingual-e5-small outputs 384-dimensional vectors.
    embedding vector(384) NOT NULL,

    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- ON recipe_embeddings 作用：指定在哪张表上创建索引（即你的“食谱嵌入向量”表）
-- USING ivfflat(...)
-- 作用：指定索引类型为 IVFFlat。
-- 背景：这是 pgvector 扩展提供的两种主要向量索引之一（另一种是 HNSW）。原理：IVFFlat 会将向量数据通过聚类算法分成多个“列表”（分区），查询时只搜索距离目标向量最近的几个分区，从而大幅减少计算量，实现快速近似搜索（牺牲极小的精度换取极快的速度）
-- WITH (lists=100)
-- 作用：设置索引列表数量为 100。背景：这个数字影响索引的精度和性能平衡。100 是一个常见值，可以根据需求调整。
--embedding：你要索引的列名（该列存储的是向量数组，如 [0.1, 0.2, ...]）。
--vector_cosine_ops：指定操作符类为余弦相似度。这意味着这个索引专门用于 <=> 操作符（即计算余弦距离）。如果你用欧式距离（<->），这里需要改成 vector_l2_ops。
CREATE INDEX IF NOT EXISTS idx_recipe_embeddings_vector
ON recipe_embeddings
USING ivfflat(embedding vector_cosine_ops)
WITH (lists=100);

CREATE INDEX IF NOT EXISTS idx_recipes_title
ON recipes(title);

CREATE UNIQUE INDEX IF NOT EXISTS  idx_recipes_url_unique
ON recipes(url) WHERE url IS NOT NULL;

