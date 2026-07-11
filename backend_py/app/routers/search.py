from fastapi import APIRouter, Query, Depends
from backend_py.coreengine.services.search_service import SearchService
from backend_py.app.schemas.search import SearchResponse
from backend_py.app.deps import get_search_service

router = APIRouter(prefix="/search", tags=["search"])

@router.get("/recipes",response_model=list[SearchResponse])
def search_recipes(
    q: str = Query(..., min_length=1),
    top_k: int = Query(10, ge=1, le=50),
    user_id: int | None = None,
    searcher:SearchService=Depends(get_search_service)
):
    return searcher.search(q, top_k=top_k, user_id=user_id)
