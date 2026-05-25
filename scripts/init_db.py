import asyncio
import uuid
import sys
from pathlib import Path

# Add parent directory to Python path so we can import 'app'
sys.path.append(str(Path(__file__).parent.parent))

from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text
from app.config import settings
from app.db.models import Base


async def init():
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)

        # Check if test tenant exists
        result = await conn.execute(
            text("SELECT * FROM tenants WHERE api_key = 'test-api-key-123'")
        )
        if not result.fetchone():
            await conn.execute(
                text("INSERT INTO tenants (id, name, api_key) VALUES (:id, :name, :api_key)"),
                {
                    "id": uuid.uuid4(),
                    "name": "Test SME",
                    "api_key": "test-api-key-123"
                }
            )
            print("Test tenant created.")
    print("Database initialized successfully.")


if __name__ == "__main__":
    asyncio.run(init())