# utils/email_sender.py

import smtplib
from email.message import EmailMessage

EMAIL_ADDRESS = "zohaib.kinectro@gmail.com"
EMAIL_PASSWORD = "vtbf beqq qnzu iloj"  # Use Gmail App Password

def send_verification_email(to_email: str, code: str, purpose: str = "verification"):
    subject = f"Your {purpose.capitalize()} Code"
    content = f"Your {purpose} code is: {code}"
    
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = EMAIL_ADDRESS
    msg['To'] = to_email
    msg.set_content(content)

    with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
        smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        smtp.send_message(msg)
