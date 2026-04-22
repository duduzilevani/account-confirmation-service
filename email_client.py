#email_client.py

import smtplib
from pathlib import Path
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.multipart import MIMEMultipart


class EmailClient:
    """Send HTML emails with an optional inline logo image."""

    def __init__(self, smtp_host: str, smtp_port: int = 25) -> None:
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port

    def send_email(
        self,
        sender: str,
        recipient: str,
        subject: str,
        body_html: str,
        image_path: str | None = None,
    ) -> None:
        msg = MIMEMultipart("related")
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = recipient

        html = f"""
        <html>
          <body>
            <div style="font-size:15px;">{body_html}</div>
            {"<br><img src='cid:logo_image' alt='Logo' style='width:250px;height:50px;'>" if image_path else ""}
          </body>
        </html>
        """

        msg.attach(MIMEText(html, "html"))

        if image_path:
            image_file = Path(image_path)
            with image_file.open("rb") as fp:
                image = MIMEImage(fp.read())
                image.add_header("Content-ID", "<logo_image>")
                msg.attach(image)

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as smtp:
            smtp.sendmail(sender, [recipient], msg.as_string())


if __name__ == "__main__":
    client = EmailClient(smtp_host="smtp.example.com")
    client.send_email(
        sender="sender@example.com",
        recipient="recipient@example.com",
        subject="Sample Email",
        body_html="Hello,<br><br>This is a sample email.",
        image_path=None,
    )