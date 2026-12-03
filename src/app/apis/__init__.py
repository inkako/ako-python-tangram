from fastapi import APIRouter

from app.apis.backend import backend_router

app_router = APIRouter()

app_router.include_router(backend_router)
