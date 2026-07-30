from fastapi import APIRouter

from app.api.marches import router as marches_router
from app.api.ordres_service import router as ordres_service_router

router = APIRouter()

router.include_router(marches_router)
router.include_router(ordres_service_router)


@router.get("/health")
def health():
    return {"status": "ok", "service": "Generateur_OS_API"}
