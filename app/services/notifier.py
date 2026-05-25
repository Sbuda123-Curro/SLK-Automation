import sendgrid
from sendgrid.helpers.mail import Mail
from app.config import settings

async def send_email(to_email: str, subject: str, html_content: str):
    if not settings.SENDGRID_API_KEY:
        print("SendGrid API key missing; email not sent.")
        return
    sg = sendgrid.SendGridAPIClient(settings.SENDGRID_API_KEY)
    message = Mail(
        from_email=settings.FROM_EMAIL,
        to_emails=to_email,
        subject=subject,
        html_content=html_content
    )
    try:
        sg.send(message)
    except Exception as e:
        print(f"Failed to send email: {e}")