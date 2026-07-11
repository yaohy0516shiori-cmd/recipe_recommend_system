from fastapi import FastAPI
from contextlib import asynccontextmanager

from backend_py.app.routers.recipes import router as recipes_router
from backend_py.app.routers.search import router as search_router
from backend_py.app.routers.user import router as user_router
from fastapi.middleware.cors import CORSMiddleware
from psycopg_pool import ConnectionPool
from backend_py.app.settings import settings
from ml_python.embedding.e5_embedder import E5Embedder

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db_pool=ConnectionPool(url=settings.DATABASE_URL)
    app.state.embedder=E5Embedder()
    yield
    app.state.db_pool.close()
    app.state.embedder=None

app = FastAPI(title="Recipe API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(recipes_router)
app.include_router(search_router)
app.include_router(user_router)

@app.get("/health")
def health_check():
    return {"status": "ok"}
