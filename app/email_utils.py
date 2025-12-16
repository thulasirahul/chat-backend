import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Optional
import logging

from app.config import settings

logger = logging.getLogger(__name__)


async def send_email(
    to_email: str,
    subject: str,
    body: str,
    html_body: Optional[str] = None
):
    """Send email asynchronously using aiosmtplib."""
    try:
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
        message["To"] = to_email

        # Add plain text part
        part1 = MIMEText(body, "plain")
        message.attach(part1)

        # Add HTML part if provided
        if html_body:
            part2 = MIMEText(html_body, "html")
            message.attach(part2)

        # Connect and send
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            start_tls=True,
        )
        logger.info(f"Email sent successfully to {to_email}")
    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {str(e)}")
        raise


async def send_new_message_notification(
    recipient_email: str,
    sender_name: str,
    room_name: str,
    message_preview: str = ""
):
    """Send notification email for new message."""
    subject = f"New message from {sender_name}"

    body = f"""
Hello,

You have a new message from {sender_name} in room "{room_name}".

{message_preview}

Log in to the chat application to view and respond.

Best regards,
{settings.SMTP_FROM_NAME}
"""

    html_body = f"""
<html>
<body>
    <h2>New Message Notification</h2>
    <p>You have a new message from <strong>{sender_name}</strong> in room "<strong>{room_name}</strong>".</p>
    {f'<p><em>{message_preview}</em></p>' if message_preview else ''}
    <p>Log in to the chat application to view and respond.</p>
    <br>
    <p>Best regards,<br>{settings.SMTP_FROM_NAME}</p>
</body>
</html>
"""

    await send_email(recipient_email, subject, body, html_body)
