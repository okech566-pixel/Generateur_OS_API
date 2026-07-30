import pytest
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.api.auth import router as auth_router
from app.api.marches import router as marches_router
from app.api.ordres_service import router as ordres_service_router
from app.api.router import router as main_router
from app.database.base import Base
from app.database.session import get_db

TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    _app = FastAPI(title="Test")
    _app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
    _app.include_router(main_router, prefix="/api")
    _app.include_router(auth_router, prefix="/api")
    _app.include_router(marches_router, prefix="/api")
    _app.include_router(ordres_service_router, prefix="/api")
    _app.dependency_overrides[get_db] = override_get_db
    with TestClient(_app) as c:
        yield c


@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
