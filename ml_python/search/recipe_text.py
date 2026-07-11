import hashlib

# These fields are used to build the embedding text.
# They are not the database schema itself. They are just the semantic search input.
SEARCH_FIELDS=[
    "title",
    "category",
    "description",
    "ingredients",
    "directions",
    "prep_time",
    "cook_time",
    "total_time",
    "calories",
    "protein_g",
    "fat_g",
    "carbohydrates_g",
]

def build_recipe_search_text(recipe):
    """Build the text that will be embedded.

    Design purpose:
    - Vector search does not need manual token splitting.
    - The embedding model handles tokenization internally.
    - We still label fields like "ingredients:" and "description:"
      so the model receives clearer context.
    """
    parts=[]
    for field in SEARCH_FIELDS:
        value=recipe.get(field)
        if value is not None and str(value).strip():
            parts.append(f"{field}: {value}")
    return "\n".join(parts)

def content_hash(text):
    """Hash the embedding source text.

    If this hash changes, it means the recipe text changed and the embedding
    should be regenerated.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()