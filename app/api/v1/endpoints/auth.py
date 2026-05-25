from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import Tenant
from app.utils.auth import create_api_key
from app.api.deps import get_current_tenant_id

router = APIRouter()

@router.post("/regenerate-key")
async def regenerate_api_key(
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Tenant).where(Tenant.id == tenant_id))
    tenant = result.scalar_one_or_none()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    new_key = create_api_key()
    tenant.api_key = new_key
    await db.commit()
    return {"api_key": new_key}