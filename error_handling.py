import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import win32evtlog
import win32evtlogutil
import traceback

import my_secrets


def handle_error(error_message, send_email=True):
    # 1. Log to Windows Event Log (always)
    try:
        win32evtlogutil.ReportEvent(
            "GTFS Script",
            1001,  # Custom Event ID for errors
            eventCategory=0,
            eventType=win32evtlog.EVENTLOG_ERROR_TYPE,
            strings=[error_message]
        )
    except:
        pass  # Don't let logging failure stop error notification
    
    # 2. Send immediate email notification
    if send_email:
        send_email_alert(error_message)

def send_email_alert(error_message):
    sender_email = secrets.email_account
    sender_password = secrets.email_password  # Use app-specific password for Gmail
    recipient_email = secrets.recipient_email
    
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = "GTFS Script Error Alert"
    
    body = f"An error occurred in your GTFS script:\n\n{error_message}"
    msg.attach(MIMEText(body, 'plain'))
    
    try:
        # For Gmail
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        print("Error notification sent successfully")
    except Exception as e:
        print(f"Failed to send notification: {e}")

def main():
    try:
        # Your code here
        print("Running main script...")
        raise ValueError("Simulated error for testing")  # Example error
        pass
    except Exception as e:
        error_msg = f"Error: {str(e)}\n\n{traceback.format_exc()}"
        handle_error(error_msg)
        raise

if __name__ == "__main__":
    main()