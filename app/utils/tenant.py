from sqlalchemy import select
from app.db.session import AsyncSessionLocal
from app.db.models import Tenant

async def get_tenant_from_api_key(api_key: str):
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Tenant).where(Tenant.api_key == api_key))
        return result.scalar_one_or_none()