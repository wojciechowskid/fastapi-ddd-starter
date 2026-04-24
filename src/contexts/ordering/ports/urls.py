from fastapi import APIRouter

from contexts.ordering.ports.http.router import router as ordering_router

router = APIRouter(prefix="/ordering")
router.include_router(ordering_router)
