import aiosmtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from pathlib import Path
from core.config import settings


TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"


def _render_otp_template(otp: str, full_name: str) -> str:
    template_path = TEMPLATE_DIR / "forgot_password_otp.html"
    html = template_path.read_text(encoding="utf-8")
    html = html.replace("{{OTP}}", otp)
    html = html.replace("{{FULL_NAME}}", full_name)
    html = html.replace("{{EXPIRE_MINUTES}}", str(settings.OTP_EXPIRE_MINUTES))
    return html


async def send_otp_email(to: str, otp: str, full_name: str) -> None:
    """Send a forgot-password OTP email via Gmail SMTP."""
    html_body = _render_otp_template(otp, full_name)

    message = MIMEMultipart("alternative")
    message["Subject"] = "Your Password Reset Code"
    message["From"] = settings.GMAIL_USER
    message["To"] = to

    message.attach(MIMEText(html_body, "html", "utf-8"))

    await aiosmtplib.send(
        message,
        hostname="smtp.gmail.com",
        port=587,
        start_tls=True,
        username=settings.GMAIL_USER,
        password=settings.GMAIL_APP_PASSWORD.get_secret_value(),
    )
