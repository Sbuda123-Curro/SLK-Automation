from .celery_app import celery_app
from app.services.scraper import scrape_tenders_for_tenant
from app.db.session import AsyncSessionLocal
import asyncio

@celery_app.task
def run_scrape_task(tenant_id: str):
    async def _run():
        async with AsyncSessionLocal() as db:
            await scrape_tenders_for_tenant(tenant_id, db)
    asyncio.run(_run())