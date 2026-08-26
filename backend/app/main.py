from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.config import get_settings
from app.routers import auth, users, recipes, brews, social

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.app_name,
    description="手冲咖啡萃取计时器 API",
    version="1.0.0",
    lifespan=lifespan,
)

_origins = settings.cors_origins_list
if not _origins and settings.debug:
    _origins = ["http://localhost:5173", "http://127.0.0.1:5173"]

if _origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(recipes.router)
app.include_router(brews.router)
app.include_router(social.router)


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
