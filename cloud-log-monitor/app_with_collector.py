import os
import json
import time
import random
import logging
import threading
from datetime import datetime
from flask import Flask, jsonify

app = Flask(__name__)

# Ensure logs directory exists
LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE = os.path.join(LOG_DIR, 'collected_logs.json')

class CloudLogHandler(logging.Handler):
    def emit(self, record):
        try:
            log_entry = {
                "timestamp": datetime.fromtimestamp(record.created).isoformat() + "Z",
                "level": record.levelname,
                "message": record.getMessage(),
                "source": "AppServer",
                "module": record.module
            }
            # Append as JSON line
            with open(LOG_FILE, 'a') as f:
                f.write(json.dumps(log_entry) + '\n')
        except Exception:
            self.handleError(record)

# Setup Logger
logger = logging.getLogger("AppLogger")
logger.setLevel(logging.DEBUG)
handler = CloudLogHandler()
logger.addHandler(handler)

# Dummy Routes
@app.route('/')
def index():
    logger.info("User accessed the main index page")
    html_content = """
    <html>
        <head><title>App Simulator</title></head>
        <body style="font-family: sans-serif; padding: 20px;">
            <h1>Log Generator App Simulator</h1>
            <p>Click the links below to simulate user activity and generate real logs.</p>
            <ul>
                <li><a href="/home" target="_blank">Visit Home Page</a> (INFO)</li>
                <li><a href="/login" target="_blank">Simulate Login</a> (INFO / WARNING)</li>
                <li><a href="/checkout" target="_blank">Simulate Checkout</a> (INFO / ERROR)</li>
                <li><a href="/api/data" target="_blank">Fetch API Data</a> (INFO / CRITICAL)</li>
                <li><a href="/logs" target="_blank">View Raw Logs JSON</a></li>
            </ul>
        </body>
    </html>
    """
    return html_content

@app.route('/home')
def home():
    logger.info("User visited home page")
    return "Welcome to the Application Home Page"

@app.route('/login')
def login():
    success = random.choice([True, False])
    if success:
        logger.info("User login successful")
        return "Login Success"
    else:
        logger.warning("Failed login attempt detected")
        return "Login Failed", 401

@app.route('/checkout')
def checkout():
    status = random.choice(['success', 'timeout', 'failed'])
    if status == 'success':
        logger.info("Payment processed successfully")
        return "Checkout Success"
    elif status == 'timeout':
        logger.error("Database timeout during checkout")
        return "Checkout Timeout", 504
    else:
        logger.error("Payment failed")
        return "Payment Failed", 500

@app.route('/api/data')
def api_data():
    if random.random() < 0.1:
        logger.critical("Memory usage high! API crashing")
        return "Internal Server Error", 500
    logger.info("API data fetched successfully")
    return jsonify({"data": "Sample API data"})

@app.route('/logs')
def get_logs():
    try:
        logs = []
        if os.path.exists(LOG_FILE):
            with open(LOG_FILE, 'r') as f:
                for line in f:
                    if line.strip():
                        logs.append(json.loads(line))
        return jsonify(logs[-50:])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Background Thread for Random Log Generation
def simulate_activity():
    messages = [
        (logging.INFO, "User updated profile"),
        (logging.INFO, "Item added to cart"),
        (logging.WARNING, "Slow response from upstream service"),
        (logging.WARNING, "Rate limit approaching for user"),
        (logging.ERROR, "404 Not Found: /missing-page"),
        (logging.ERROR, "Connection refused to payment gateway"),
        (logging.CRITICAL, "Disk space critically low"),
        (logging.CRITICAL, "Unauthorized access attempt to admin console")
    ]
    
    while True:
        try:
            level, msg = random.choice(messages)
            logger.log(level, msg)
            time.sleep(3)
        except Exception as e:
            print(f"Log generation error: {e}")
            time.sleep(3)

if __name__ == '__main__':
    # Start background thread
    activity_thread = threading.Thread(target=simulate_activity, daemon=True)
    activity_thread.start()
    
    # Run Flask app
    app.run(debug=True, use_reloader=False, port=5000)
