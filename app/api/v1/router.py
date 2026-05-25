from fastapi import APIRouter
from app.api.v1.endpoints import tenders, proposals, vault, auth

api_router = APIRouter()

api_router.include_router(tenders.router, prefix="/tenders", tags=["tenders"])
api_router.include_router(proposals.router, prefix="/proposals", tags=["proposals"])
api_router.include_router(vault.router, prefix="/vault", tags=["vault"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])