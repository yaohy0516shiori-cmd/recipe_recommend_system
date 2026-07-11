# Recommendation System Structure

The recommendation system is split into two independent concerns.

## 1. Retrieval

Location:

```text
ml_python/app/retrieval/
```

Retrieval finds candidate recipes from the recipe database.

Current retrievers:

```text
BM25Search           keyword retrieval
HashingVectorSearch  dependency-free vector-style retrieval
HybridRetriever      merges both candidate lists
```

Later replacement:

```text
HashingVectorSearch -> SentenceTransformer + FAISS
```

The retrieval layer does not know long-term user preferences. It only answers:

```text
Which recipes are relevant to this input query?
```

## 2. Personalization and Ranking

Location:

```text
ml_python/app/personalization/
ml_python/app/ranking/
```

Personalization stores user preference weights from clicks, saves, skips, likes,
ratings, and dislikes.

Ranking combines:

```text
retrieval_score
ingredient_coverage
tag_match
user_preference_score
missing_penalty
restriction_conflict
```

This layer answers:

```text
Among relevant candidates, which recipes should this user see first?
```

## Runtime Flow

```text
detected ingredients + text input
        |
        v
RecommendationRequest
        |
        v
HybridRetriever
        |
        v
CandidateRecipe list
        |
        v
RuleRanker + UserProfile
        |
        v
RankedRecipe list
```

## Training Path

The current implementation does not need training. It is a cold-start baseline.

When feedback exists, collect rows like:

```csv
user_id,query,recipe_id,position,action,rating,timestamp
u001,"tomato egg quick",r001,1,save,5,2026-06-30T18:00:00
```

Then train a Learning-to-Rank model using the same features currently produced
by `FeatureBuilder`.
