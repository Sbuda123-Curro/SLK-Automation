from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db.session import get_db
from app.utils.tenant import get_tenant_from_api_key
from app.api.v1.router import api_router

app = FastAPI(title=settings.PROJECT_NAME)

# CORS (allow frontend calls)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com", "https://your-frontend.vercel.app"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tenant middleware using API key
@app.middleware("http")
async def tenant_middleware(request: Request, call_next):
    # Skip for docs and health
    if request.url.path in ["/health", "/docs", "/openapi.json", "/redoc"]:
        return await call_next(request)

    api_key = request.headers.get("X-API-Key")
    if not api_key:
        return HTTPException(status_code=401, detail="Missing X-API-Key header")

    tenant = await get_tenant_from_api_key(api_key)
    if not tenant:
        return HTTPException(status_code=403, detail="Invalid API key")

    request.state.tenant_id = tenant.id
    response = await call_next(request)
    return response

# Health check
@app.get("/health")
async def health():
    return {"status": "ok", "service": "tender-automation"}

# Include API router
app.include_router(api_router, prefix="/api/v1")