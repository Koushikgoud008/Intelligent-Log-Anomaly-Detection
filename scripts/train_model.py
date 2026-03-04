import os
import pandas as pd
from supabase import create_client
from dotenv import load_dotenv

import sys
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.anomaly_model import LogAnomalyDetector

load_dotenv()
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_KEY"))

def train_and_save():
    # 1. Pull all feature vectors
    response = supabase.table("log_features").select("*").execute()
    data = response.data
    
    if not data:
        print("No features found to train on.")
        return

    df = pd.DataFrame(data)
    os.makedirs("data", exist_ok=True)
    # 2. Train the detector
    detector = LogAnomalyDetector(contamination=0.1) # Expecting 10% anomalies
    if detector.train(df):
        # 3. Save locally
        detector.save_model("data/model.joblib")
        print("Model saved to data/model.joblib")

if __name__ == "__main__":
    train_and_save()