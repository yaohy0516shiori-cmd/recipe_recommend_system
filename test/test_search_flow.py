from fastapi.testclient import TestClient
from backend_py.app.main import app

# test client for the API
client = TestClient(app)

def test_search_flow():
    response = client.get("/search/recipes",params={"query":"pasta","top_k":5})

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) <= 5

    if data:
        assert "id" in data[0]
        assert "title" in data[0]
        assert "similarity" in data[0]

from backend_py.coreengine.db.postgre import get_connection

def test_upload_recipe_creating_embedding():
    payload ={
        "title": "Test Tomato Egg Unique Flow",
        "ingredients": "tomato, egg, salt",
        "directions": "Stir fry tomato and egg together.",
        "description": "A simple tomato egg dish.",
        "category": "test",
        "prep_time": 10,
        "cook_time": 10,
        "total_time": 20,
        "calories": 100,
        "carbohydrates_g": 10,
        "fat_g": 10,
        "protein_g": 10,
        "instructions_list": "Stir fry tomato and egg together.",
        "url": "https://www.google.com",
        "image": "https://www.google.com/image.jpg"
    }

    # connect and upload recipe using the API
    response = client.post("/recipes/upload",json=payload)
    assert response.status_code == 200
    recipe=response.json()
    assert recipe["id"] is not None
    assert recipe["title"] == payload["title"]

    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM recipe_embeddings WHERE recipe_id = %s", (recipe["id"],))
            row = cur.fetchone()
        
        assert row is not None
        assert row["recipe_id"] == recipe["id"]
        assert row["model_name"] == "intfloat/multilingual-e5-small"
    finally:
        conn.close()

def test_upload_is_searchable():
    payload ={
        "title": "unique title",
        "ingredients": "unique ingredients",
        "directions": "unique directions",
        "description": "unique description",
        "category": "unique category",
        "prep_time": 10,
        "cook_time": 10,
        "total_time": 20
    }
    upload_response = client.post("/recipes/upload",json=payload)
    assert upload_response.status_code == 200

    search_response = client.get("/search/recipes",params={"query":"unique title","top_k":10})

    assert search_response.status_code == 200
    results = search_response.json()
    titles = [result["title"] for result in results]
    assert "unique title" in titles

from backend_py.app.routers.search import get_searcher

def test_search_service_is_cached():
    service1 = get_searcher()
    service2 = get_searcher()

    assert service1 is service2
    assert service1.embedder is service2.embedder