from .celery_app import celery_app
from app.services.notifier import send_email
import asyncio

@celery_app.task
def send_relevant_tender_email(to_email: str, tender_title: str, tender_url: str):
    subject = f"Relevant Tender: {tender_title}"
    html = f"<p>We found a relevant tender: <a href='{tender_url}'>{tender_title}</a></p>"
    asyncio.run(send_email(to_email, subject, html))