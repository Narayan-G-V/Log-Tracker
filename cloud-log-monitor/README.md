# Cloud-Based Log Monitoring System

This is a demo application for a cloud-based log monitoring system. It consists of three components:
1. **Application**: A Flask web application that generates simulated activity and logs.
2. **Dashboard**: A Streamlit dashboard for real-time monitoring of logs.
3. **Alert System**: A Python script that monitors logs and sends email alerts for critical events.

## Prerequisites

- Python 3.8+
- pip

## Installation

1. Clone or download this repository.
2. Install the required dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

You will need to open three separate terminal windows to run all components simultaneously.

**Terminal 1: Start the Flask Application**
```bash
python app_with_collector.py
```
This will start the web app at `http://127.0.0.1:5000` and begin generating logs into `logs/collected_logs.json`.

**Terminal 2: Start the Streamlit Dashboard**
```bash
streamlit run dashboard.py
```
This will open the real-time monitoring dashboard in your browser.

**Terminal 3: Start the Alert System**
```bash
python alert.py
```
This script will monitor the logs and print email alerts to the console (unless configured with real SMTP credentials).
