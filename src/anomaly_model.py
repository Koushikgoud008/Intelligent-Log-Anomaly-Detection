import numpy as np
from sklearn.ensemble import IsolationForest
import joblib # For saving/loading the model

class LogAnomalyDetector:
    def __init__(self, contamination=0.05):
        """
        contamination: The expected proportion of outliers in the data.
        """
        self.model = IsolationForest(
            n_estimators=100, 
            contamination=contamination, 
            random_state=42
        )
        self.features = ['log_count', 'error_count', 'warn_count', 'error_ratio', 'log_velocity']

    def train(self, df):
        if len(df) < 5:
            print("Not enough data to train. Need at least 5 windows.")
            return False
        
        X = df[self.features]
        self.model.fit(X)
        print("Model trained successfully.")
        return True

    def predict(self, X_vector):
        """
        Returns: 1 for normal, -1 for anomaly
        And the raw anomaly score (lower is more anomalous)
        """
        # X_vector should be a 2D array or DataFrame row
        prediction = self.model.predict(X_vector)
        score = self.model.decision_function(X_vector)
        return prediction[0], score[0]

    def save_model(self, path="data/model.joblib"):
        joblib.dump(self.model, path)