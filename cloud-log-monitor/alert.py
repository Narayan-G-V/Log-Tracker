import os
import json
import time
import smtplib
from email.message import EmailMessage

# ==========================================
# CONFIGURATION
# ==========================================
SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_email@gmail.com"  # Replace with real email
SENDER_PASSWORD = "your_app_password"  # Replace with real app password
RECEIVER_EMAIL = "receiver_email@gmail.com" # Replace with real receiver email

# Polling interval in seconds
POLL_INTERVAL = 5

LOG_FILE = os.path.join(os.path.dirname(__file__), 'logs', 'collected_logs.json')

def send_alert_email(log_entry):
    level = log_entry.get('level', 'UNKNOWN')
    timestamp = log_entry.get('timestamp', 'UNKNOWN_TIME')
    message = log_entry.get('message', 'No message provided')
    source = log_entry.get('source', 'Unknown Source')

    subject = f"🚨 Alert: [{level}] detected in Log Monitoring System"
    body = f"""
    An alert has been triggered in the Log Monitoring System.

    Details:
    - Timestamp: {timestamp}
    - Level: {level}
    - Source: {source}
    - Message: {message}

    Please investigate this issue immediately.
    """

    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Attempting to send alert email for {level}...")
    
    # Check if dummy credentials are still in place
    if SENDER_EMAIL == "your_email@gmail.com":
        print(f"  -> [DUMMY MODE] Email would have been sent: Subject: {subject}")
        print(f"  -> [DUMMY MODE] Please configure real credentials to send actual emails.")
        return True

    try:
        msg = EmailMessage()
        msg.set_content(body)
        msg['Subject'] = subject
        msg['From'] = SENDER_EMAIL
        msg['To'] = RECEIVER_EMAIL

        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT)
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Alert email sent successfully.")
        return True
    except Exception as e:
        print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] Failed to send alert email: {e}")
        return False

def monitor_logs():
    alerted_ids = set()
    print("Starting Log Monitoring Alert System...")
    print(f"Watching file: {LOG_FILE}")
    
    while True:
        if os.path.exists(LOG_FILE):
            try:
                with open(LOG_FILE, 'r') as f:
                    for line in f:
                        if line.strip():
                            try:
                                log_entry = json.loads(line)
                                # Create a unique ID for the log (timestamp + message is usually unique enough for this demo)
                                log_id = f"{log_entry.get('timestamp')}_{log_entry.get('message')}"
                                
                                level = log_entry.get('level')
                                if level in ['ERROR', 'CRITICAL'] and log_id not in alerted_ids:
                                    # Send alert
                                    send_alert_email(log_entry)
                                    # Mark as alerted
                                    alerted_ids.add(log_id)
                            except json.JSONDecodeError:
                                pass # Ignore malformed lines
            except Exception as e:
                print(f"Error reading logs: {e}")
                
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    monitor_logs()
