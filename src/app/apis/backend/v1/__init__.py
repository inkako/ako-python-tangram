from fastapi import APIRouter

from app.modules.demo.routers import demo_router
from app.platform.auth.authn.setup import authn

v1_router = APIRouter(prefix="/v1", tags=["DEMO"])

v1_router.include_router(demo_router)
v1_router.include_router(authn.router)
