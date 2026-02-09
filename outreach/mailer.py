import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from . import config

def send_email(to_email, subject, body):
    """
    Sends a plain text email via SMTP.
    """
    if not config.SMTP_USER or not config.SMTP_PASSWORD:
        print("SMTP credentials not configured. Skipping email send.")
        return False

    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = config.SENDER_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject

        msg.attach(MIMEText(body, 'plain'))

        # Connect and send
        with smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT) as server:
            server.starttls()  # Upgrade to secure connection
            server.login(config.SMTP_USER, config.SMTP_PASSWORD)
            server.send_message(msg)
            
        return True
    except Exception as e:
        print(f"Failed to send email to {to_email}: {e}")
        return False
