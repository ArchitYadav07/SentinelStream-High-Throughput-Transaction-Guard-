import smtplib
from email.mime.text import MIMEText
from celery import Celery

celery_app = Celery("fraud_tasks", broker="redis://localhost:6379/0")

# --- EMAIL CONFIGURATION ---
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "kavyasarun0@gmail.com" 
SENDER_PASSWORD = "Kavyasarun@5678" # Not your regular password!
# ---------------------------

@celery_app.task(name="tasks.send_fraud_alert")
def send_fraud_alert(user_id: int, amount: float, reason: str):
    recipient = "archityadav0007@gmail.com" # Where the alert goes
    
    subject = f"🚨 FRAUD ALERT: User {user_id}"
    body = f"""
    Suspicious transaction detected!
    
    User ID: {user_id}
    Amount: ${amount}
    Reason: {reason}
    
    Please review this transaction in the admin dashboard.
    """
    
    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = SENDER_EMAIL
    msg["To"] = recipient

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls() # Secure the connection
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        print(f"✅ Alert email sent to {recipient}")
    except Exception as e:
        print(f"❌ Failed to send email: {e}")

