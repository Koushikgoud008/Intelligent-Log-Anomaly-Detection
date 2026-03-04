import requests
import random
from datetime import datetime
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime, timezone
API_URL = "http://localhost:8082/ingest"

def simulate_system_behavior():
    """Generates a burst of logs based on system state."""
    # 80% Normal, 15% Warning (High Traffic), 5% Critical (Crash)
    roll = random.random()
    if roll < 0.8:
        state, count = "INFO", random.randint(10, 20)
    elif roll < 0.95:
        state, count = "WARN", random.randint(30, 50)
    else:
        state, count = "ERROR", random.randint(60, 100)

    print(f"[{datetime.now()}] Generating {count} logs for state: {state}")

    for _ in range(count):
        log_packet = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "service": random.choice(["api-gateway", "auth-service", "payment-v2"]),
            "location": random.choice(["us-east", "eu-west", "ap-south"]),
            "level": state,
            "message": get_message_for_state(state)
        }
        try:
            requests.post(API_URL, json=log_packet)
        except Exception as e:
            print(f"Error sending log: {e}")

def get_message_for_state(state):
    messages = {
        "INFO": ["User logged in", "GET /api/v1/resource 200", "Health check passed"],
        "WARN": ["Slow response time: 450ms", "Rate limit near threshold", "Disk usage at 85%"],
        "ERROR": ["Database connection timeout", "NullPointerException in payment flow", "Connection Refused: port 5432"]
    }
    return random.choice(messages[state])

# --- Scheduler Setup ---
scheduler = BlockingScheduler()
# Run every 10 minutes
scheduler.add_job(simulate_system_behavior, 'interval', minutes=1, next_run_time=datetime.now())

if __name__ == "__main__":
    print("Log Generator Started. Pulsing every 1 minutes...")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        pass