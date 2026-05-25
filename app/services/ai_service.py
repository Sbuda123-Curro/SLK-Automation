import openai
from app.config import settings

openai.api_key = settings.OPENAI_API_KEY

async def summarize_tender_text(text: str) -> str:
    if not text:
        return "No description provided."
    prompt = f"Summarize the following tender opportunity in 3 bullet points:\n\n{text[:3000]}"
    try:
        response = await openai.ChatCompletion.acreate(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
            temperature=0.3
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Summarization failed: {str(e)}"

async def generate_proposal_text(tender_description: str, company_context: str = "") -> str:
    prompt = f"""
You are a proposal writer for a South African SME. Write a professional proposal cover letter based on this tender:

Tender details:
{tender_description[:2000]}

Company background:
{company_context[:1000]}

Write a compelling proposal (max 500 words).
"""
    try:
        response = await openai.ChatCompletion.acreate(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=800,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Proposal generation failed: {str(e)}"