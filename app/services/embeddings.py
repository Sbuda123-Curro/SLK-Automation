import openai
from app.config import settings

openai.api_key = settings.OPENAI_API_KEY

async def get_embedding(text: str) -> list:
    """Generate OpenAI embedding (1536 dimensions)"""
    if not text:
        return [0.0] * 1536
    response = await openai.Embedding.acreate(
        model="text-embedding-ada-002",
        input=text[:8000]  # truncate to fit
    )
    return response.data[0].embedding