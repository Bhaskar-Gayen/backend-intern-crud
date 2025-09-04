from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .database import async_engine, Base
from .routers import auth, posts, comments, likes
from .config import get_settings

settings=get_settings()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create database tables on startup
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    # Cleanup on shutdown
    await async_engine.dispose()

app = FastAPI(
    title=settings.app_name,
    description="A simple CRUD API with authentication for blog posts using PostgreSQL",
    version=settings.app_version,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(posts.router, prefix="/api/posts", tags=["posts"])
app.include_router(comments.router)
app.include_router(likes.router)


@app.get("/")
async def read_root():
    return {
        "message": f"Welcome to {settings.app_name}",
        "version": settings.app_version,
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "database": "postgresql"}