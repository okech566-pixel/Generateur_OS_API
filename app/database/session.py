import logging
from urllib.parse import urlparse

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

logger = logging.getLogger(__name__)

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def ensure_database_exists():
    if "postgresql" not in settings.DATABASE_URL:
        return
    if ".neon.tech" in settings.DATABASE_URL:
        logger.info("Neon detected: creation de base non applicable.")
        check_database_connection()
        return
    url = urlparse(settings.DATABASE_URL)
    db_name = url.path.lstrip("/")
    default_url = (
        f"postgresql+psycopg://{url.username}:{url.password}"
        f"@{url.hostname}:{url.port}/postgres"
    )
    try:
        eng = create_engine(default_url, pool_pre_ping=True, connect_args={"connect_timeout": 3})
        with eng.connect() as conn:
            conn.execute(text("COMMIT"))
            result = conn.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": db_name},
            )
            if not result.fetchone():
                conn.execute(text(f'CREATE DATABASE "{db_name}"'))
                logger.info("Base de donnees '%s' creee.", db_name)
            else:
                logger.info("Base de donnees '%s' existe deja.", db_name)
        eng.dispose()
    except Exception as exc:
        logger.error(
            "Impossible de verifier/creer la base '%s' : %s",
            db_name, exc,
        )


def init_tables():
    from app.database.base import Base
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as exc:
        logger.warning("Impossible de creer les tables : %s", exc)


def check_database_connection() -> bool:
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        logger.info("Connexion a la base de donnees etablie.")
        return True
    except Exception as exc:
        logger.critical("Impossible de se connecter a la base de donnees : %s", exc)
        return False


def get_db():
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
