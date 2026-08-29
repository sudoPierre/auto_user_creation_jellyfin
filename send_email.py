import os
import re
from datetime import datetime
from pathlib import Path

import sib_api_v3_sdk
from dotenv import load_dotenv
from sib_api_v3_sdk.rest import ApiException

load_dotenv(Path(__file__).parent / ".env")

BREVO_API_KEY = os.environ["BREVO_API_KEY"]
SENDER_EMAIL = os.environ["SENDER_EMAIL"]
SENDER_NAME = os.environ["SENDER_NAME"]
TEMPLATE_PATH = Path(__file__).parent / "email_template.html"


def render_template(path: Path, variables: dict) -> str:
    content = path.read_text(encoding="utf-8")
    for key, value in variables.items():
        content = content.replace("{{" + key + "}}", str(value))
    # Warn about any unreplaced placeholders
    remaining = re.findall(r"\{\{(\w+)\}\}", content)
    if remaining:
        print(f"Warning: unreplaced template variables: {remaining}")
    return content


def send_email(
    to_email: str,
    to_name: str,
    subject: str,
    html_content: str,
    from_email: str,
    from_name: str,
) -> None:
    configuration = sib_api_v3_sdk.Configuration()
    configuration.api_key["api-key"] = BREVO_API_KEY

    api = sib_api_v3_sdk.TransactionalEmailsApi(
        sib_api_v3_sdk.ApiClient(configuration)
    )

    mail = sib_api_v3_sdk.SendSmtpEmail(
        to=[{"email": to_email, "name": to_name}],
        sender={"email": from_email, "name": from_name},
        subject=subject,
        html_content=html_content,
    )

    try:
        response = api.send_transac_email(mail)
        print(f"Email sent — message ID: {response.message_id}")
    except ApiException as e:
        print(f"Failed to send email: {e}")
        raise


if __name__ == "__main__":
    variables = {
        "subject": "Welcome to Jellyfin!",
        "title": "Your account is ready",
        "recipient_name": "John Doe",
        "message": "Your Jellyfin account has been created. You can now log in and start streaming.",
        "sender_name": "Jellyfin Admin",
        "year": datetime.now().year,
    }

    html = render_template(TEMPLATE_PATH, variables)

    send_email(
        to_email="john.doe@example.com",
        to_name="John Doe",
        subject=variables["subject"],
        html_content=html,
        from_email=SENDER_EMAIL,
        from_name=SENDER_NAME,
    )
