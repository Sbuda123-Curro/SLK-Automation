from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.session import get_db
from app.db.models import ComplianceDocument
from app.api.deps import get_current_tenant_id
from app.services.vault import store_document
from uuid import UUID

router = APIRouter()

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    doc_type: str = "general",
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    content = await file.read()
    # Simple text extraction (for PDF/DOCX you'd add more logic)
    text = content.decode("utf-8", errors="ignore")
    await store_document(tenant_id, file.filename, text, doc_type, db)
    return {"message": "Document uploaded and indexed"}

@router.get("/")
async def list_documents(
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ComplianceDocument).where(ComplianceDocument.tenant_id == tenant_id))
    docs = result.scalars().all()
    return docs

@router.delete("/{doc_id}")
async def delete_document(
    doc_id: UUID,
    tenant_id: str = Depends(get_current_tenant_id),
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ComplianceDocument).where(ComplianceDocument.id == doc_id, ComplianceDocument.tenant_id == tenant_id))
    doc = result.scalar_one_or_none()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    await db.delete(doc)
    await db.commit()
    return {"message": "Document deleted"}