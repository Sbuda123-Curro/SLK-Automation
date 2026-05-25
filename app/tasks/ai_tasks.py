from .celery_app import celery_app
from app.services.ai_service import summarize_tender_text, generate_proposal_text
from app.services.embeddings import get_embedding
from app.db.session import AsyncSessionLocal
from app.db.models import Tender, Proposal
from sqlalchemy import select
import asyncio

@celery_app.task
def summarize_tender_task(tender_id: str):
    async def _run():
        async with AsyncSessionLocal() as db:
            tender = (await db.execute(select(Tender).where(Tender.id == tender_id))).scalar_one_or_none()
            if tender and not tender.summary:
                summary = await summarize_tender_text(tender.description or tender.title)
                tender.summary = summary
                # Generate embedding
                emb = await get_embedding(tender.description or tender.title)
                tender.embedding = emb
                tender.status = "summarized"
                await db.commit()
    asyncio.run(_run())

@celery_app.task
def generate_proposal_task(proposal_id: str, tenant_id: str):
    async def _run():
        async with AsyncSessionLocal() as db:
            proposal = (await db.execute(select(Proposal).where(Proposal.id == proposal_id))).scalar_one_or_none()
            if not proposal:
                return
            tender = (await db.execute(select(Tender).where(Tender.id == proposal.tender_id))).scalar_one_or_none()
            if not tender:
                return
            # Simple company context (could fetch from company profile)
            company_context = "South African SME seeking to provide services."
            content = await generate_proposal_text(tender.description or tender.title, company_context)
            proposal.content = content
            proposal.status = "generated"
            await db.commit()
    asyncio.run(_run())