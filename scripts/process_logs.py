import os
import sys
import pandas as pd
import joblib
from datetime import datetime, timezone, timedelta
from supabase import create_client
from dotenv import load_dotenv

# Fixing the pathing issue for 'src'
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.feature_engineering import FeatureExtractor
from src.anomaly_model import LogAnomalyDetector
from src.rca_engine import RCAEngine

load_dotenv()

# Initialize Supabase
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

def run_etl():
    print(f"--- 🚀 ETL & Analysis Started at {datetime.now()} ---")
    
    # 1. Define the time window (Look back 15 mins to be safe)
    lookback_time = (datetime.now(timezone.utc) - timedelta(minutes=15)).isoformat()
    
    # 2. Fetch raw logs
    response = supabase.table("logs")\
        .select("*")\
        .gt("timestamp", lookback_time)\
        .execute()
    
    logs = response.data
    if not logs or len(logs) < 1:
        print("📭 No logs found in the last 15 minutes. skipping...")
        return

    df_logs = pd.DataFrame(logs)
    print(f"📊 Processing {len(logs)} logs...")

    # 3. Feature Engineering
    extractor = FeatureExtractor(df_logs)
    features = extractor.extract_features()
    
    # 4. Anomaly Detection (Phase 3)
    model_path = "data/model.joblib"
    is_anomaly = False
    anomaly_score = 0.0
    
    if os.path.exists(model_path):
        detector = LogAnomalyDetector()
        detector.model = joblib.load(model_path)
        
        # Prepare 1-row DataFrame for prediction
        X_new = pd.DataFrame([features])[detector.features]
        pred, score = detector.predict(X_new)
        
        is_anomaly = True if pred == -1 else False
        anomaly_score = float(score)
        print(f"🧠 ML Result: {'🚨 ANOMALY' if is_anomaly else '✅ NORMAL'} (Score: {anomaly_score:.4f})")
    else:
        print("⚠️ Model file not found. Skipping prediction (Run train_model.py first).")

    # 5. Root Cause Analysis (Phase 4)
    dominant_issue = "None"
    suggested_fix = "System healthy"
    
    if is_anomaly:
        rca = RCAEngine()
        dominant_issue, suggested_fix = rca.analyze(df_logs)
        print(f"🔎 RCA: {dominant_issue} | Fix: {suggested_fix}")

    # 6. Save results to 'log_features' table
    # Mapping keys to match your Supabase column names
    feature_record = {
        "window_end_time": datetime.now(timezone.utc).isoformat(),
        "log_count": features["log_count"],
        "error_count": features["error_count"],
        "warn_count": features["warn_count"],
        "log_velocity": features["log_velocity"],
        "error_ratio": features["error_ratio"],
        "anomaly_score": anomaly_score,
        "is_anomaly": is_anomaly,
        "dominant_issue": dominant_issue,
        "suggested_fix": suggested_fix
    }

    try:
        supabase.table("log_features").insert(feature_record).execute()
        print("💾 Analysis successfully saved to Supabase.")
    except Exception as e:
        print(f"❌ Database Insert Error: {e}")

if __name__ == "__main__":
    run_etl()