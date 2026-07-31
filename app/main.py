import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from app.api.auth import router as auth_router
from app.api.router import router as main_router
from app.core.config import settings
from app.database.session import check_database_connection, engine

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL, logging.INFO))
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Demarrage de %s v%s", settings.APP_NAME, settings.APP_VERSION)
    if not check_database_connection():
        raise RuntimeError(
            "La base de donnees est inaccessible. "
            "Verifiez votre configuration et executez d'abord :\n"
            "  python scripts/init_db.py\n"
            "  python scripts/migrate.py"
        )
    logger.info("Base de donnees accessible. Pret a servir les requetes.")
    yield
    logger.info("Arret de %s", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(main_router, prefix="/api")
app.include_router(auth_router, prefix="/api")


@app.get("/")
def root():
    return {
        "application": settings.APP_NAME,
        "status": "online",
        "version": settings.APP_VERSION,
    }


@app.get("/health")
def health():
    db_status = "connected"
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_status = "disconnected"
    return {"status": "healthy", "database": db_status}
