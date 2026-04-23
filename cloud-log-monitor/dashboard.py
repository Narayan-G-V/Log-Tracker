import os
import json
import time
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Cloud-Based Log Monitoring System", layout="wide")

# File paths
LOG_FILE = os.path.join(os.path.dirname(__file__), 'logs', 'collected_logs.json')

# Auto-refresh interval (in seconds)
REFRESH_RATE = 3

def load_logs():
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            for line in f:
                if line.strip():
                    logs.append(json.loads(line))
    return logs

def main():
    st.title("☁️ Cloud-Based Log Monitoring System")

    # Load data
    logs = load_logs()

    if not logs:
        st.info("No logs found. Please start the Flask application to generate logs.")
        time.sleep(REFRESH_RATE)
        st.rerun()

    df = pd.DataFrame(logs)
    
    # Ensure columns exist even if data is empty or missing fields
    if "level" not in df.columns:
        df["level"] = "UNKNOWN"
    if "message" not in df.columns:
        df["message"] = ""
    if "source" not in df.columns:
        df["source"] = ""
    if "timestamp" not in df.columns:
        df["timestamp"] = ""

    # Sort by timestamp descending
    df = df.sort_values(by="timestamp", ascending=False).reset_index(drop=True)

    # Sidebar Filter
    st.sidebar.header("Filter Logs")
    level_options = ["ALL", "INFO", "WARNING", "ERROR", "CRITICAL"]
    selected_level = st.sidebar.selectbox("Select Log Level", level_options)

    # Filter data based on selection
    if selected_level != "ALL":
        filtered_df = df[df["level"] == selected_level]
    else:
        filtered_df = df

    # CRITICAL ALERT BANNER
    # Check if any critical log in the last 10 entries
    recent_logs = df.head(10)
    if "CRITICAL" in recent_logs["level"].values:
        st.error("🚨 CRITICAL EVENT DETECTED in the most recent logs! Please investigate immediately.")

    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    total_logs = len(df)
    error_logs = len(df[df["level"] == "ERROR"])
    warning_logs = len(df[df["level"] == "WARNING"])
    critical_logs = len(df[df["level"] == "CRITICAL"])

    col1.metric("Total Logs", total_logs)
    col2.metric("WARNING", warning_logs)
    col3.metric("ERROR", error_logs)
    col4.metric("CRITICAL", critical_logs)

    st.markdown("---")

    # Main area columns
    chart_col, table_col = st.columns([1, 2])

    with chart_col:
        st.subheader("Log Count by Level")
        level_counts = df["level"].value_counts()
        st.bar_chart(level_counts)

    with table_col:
        st.subheader("Real-Time Logs")
        
        # Color coding function for the dataframe
        def highlight_row(row):
            level = row.get("level", "")
            if level in ["CRITICAL", "ERROR"]:
                return ["background-color: rgba(255, 0, 0, 0.2)"] * len(row)
            elif level == "WARNING":
                return ["background-color: rgba(255, 165, 0, 0.2)"] * len(row)
            elif level == "INFO":
                return ["background-color: rgba(0, 128, 0, 0.2)"] * len(row)
            return [""] * len(row)

        st.dataframe(
            filtered_df[["timestamp", "level", "source", "message"]].style.apply(highlight_row, axis=1),
            use_container_width=True,
            height=400
        )

    # Auto refresh
    time.sleep(REFRESH_RATE)
    st.rerun()

if __name__ == '__main__':
    main()
