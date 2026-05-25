from app.db.models import ComplianceDocument
import uuid

async def store_document(tenant_id: str, filename: str, content_text: str, doc_type: str, db):
    doc = ComplianceDocument(
        id=uuid.uuid4(),
        tenant_id=tenant_id,
        filename=filename,
        content_text=content_text,
        doc_type=doc_type
    )
    db.add(doc)
    await db.commit()