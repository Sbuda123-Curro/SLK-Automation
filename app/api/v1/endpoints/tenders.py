from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import Tender
from app.api.deps import get_current_tenant_id
from app.services.scraper import scrape_tenders_for_tenant
from app.tasks.ai_tasks import summarize_tender_task
from uuid import UUID

router = APIRouter()

@router.get("/")
async def list_tenders(
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Tender).where(Tender.tenant_id == tenant_id))
    tenders = result.scalars().all()
    return tenders

@router.post("/scrape")
async def trigger_scrape(
    background_tasks: BackgroundTasks,
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    background_tasks.add_task(scrape_tenders_for_tenant, tenant_id, db)
    return {"message": "Scraping started in background"}

@router.post("/{tender_id}/summarize")
async def summarize_tender(
    tender_id: UUID,
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    # Check tender belongs to tenant
    tender = await db.execute(select(Tender).where(Tender.id == tender_id, Tender.tenant_id == tenant_id))
    tender_obj = tender.scalar_one_or_none()
    if not tender_obj:
        raise HTTPException(status_code=404, detail="Tender not found")
    summarize_tender_task.delay(str(tender_id))
    return {"message": "Summarization queued"}