from fastapi import APIRouter

from .v1 import v1_router

backend_router = APIRouter(prefix="/api")

backend_router.include_router(v1_router)
