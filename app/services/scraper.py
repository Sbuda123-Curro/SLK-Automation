import feedparser
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.db.models import Tender
import uuid


async def scrape_tenders_for_tenant(tenant_id: str, db: AsyncSession):
    # Example RSS feed (South African eTenders)
    url = "https://etenders.treasury.gov.za/rss"
    feed = feedparser.parse(url)

    for entry in feed.entries[:10]:  # limit for testing
        # Check for duplicate
        existing = await db.execute(
            select(Tender).where(
                Tender.external_id == entry.id,
                Tender.tenant_id == tenant_id
            )
        )
        if existing.scalar_one_or_none():
            continue

        tender = Tender(
            id=uuid.uuid4(),
            tenant_id=tenant_id,
            external_id=entry.id,
            source_url=entry.link,
            title=entry.title,
            description=entry.summary,
            closing_date=None,  # Parse if available
            status="scraped"
        )
        db.add(tender)
    await db.commit()