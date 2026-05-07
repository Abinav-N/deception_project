import smtplib
from email.mime.text import MIMEText

# ✅ CONFIGURATION (replace with your real values)
ALERT_EMAIL_SENDER = "cybersec308@gmail.com"
ALERT_EMAIL_PASSWORD = "kgrk eflw offi djwd"
ALERT_EMAIL_RECEIVER = "athrey7@gmail.com"
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_email_alert(subject, message):
    msg = MIMEText(message)
    msg['From'] = ALERT_EMAIL_SENDER
    msg['To'] = ALERT_EMAIL_RECEIVER
    msg['Subject'] = subject

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(ALERT_EMAIL_SENDER, ALERT_EMAIL_PASSWORD)
            server.sendmail(ALERT_EMAIL_SENDER, ALERT_EMAIL_RECEIVER, msg.as_string())
        print(f"[EMAIL SENT] {subject}")
    except Exception as e:
        print(f"[EMAIL ERROR] {e}")
