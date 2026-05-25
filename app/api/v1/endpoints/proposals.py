from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import Proposal, Tender
from app.api.deps import get_current_tenant_id
from app.tasks.ai_tasks import generate_proposal_task
from uuid import UUID

router = APIRouter()


@router.post("/{tender_id}")
async def create_proposal(
        tender_id: UUID,
        tenant_id: str = Depends(get_current_tenant_id),
        db: AsyncSession = Depends(get_db)
):
    # Verify tender exists and belongs to tenant
    tender = await db.execute(select(Tender).where(Tender.id == tender_id, Tender.tenant_id == tenant_id))
    if not tender.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Tender not found")

    # Create proposal record
    proposal = Proposal(tenant_id=tenant_id, tender_id=tender_id, status="pending")
    db.add(proposal)
    await db.commit()
    await db.refresh(proposal)

    # Queue generation task
    generate_proposal_task.delay(str(proposal.id), tenant_id)
    return {"proposal_id": proposal.id, "message": "Proposal generation queued"}


@router.get("/{proposal_id}")
async def get_proposal(
        proposal_id: UUID,
        tenant_id: str = Depends(get_current_tenant_id),
        db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Proposal).where(Proposal.id == proposal_id, Proposal.tenant_id == tenant_id))
    proposal = result.scalar_one_or_none()
    if not proposal:
        raise HTTPException(status_code=404, detail="Proposal not found")
    return proposal