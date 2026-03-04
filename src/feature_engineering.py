import pandas as pd
import numpy as np

class FeatureExtractor:
    def __init__(self, df):
        """
        df: Pandas DataFrame containing columns [timestamp, level, message]
        """
        self.df = df

    def extract_features(self):
        if self.df.empty:
            return None
        
        # 1. Basic Counts
        total_logs = len(self.df)
        error_count = len(self.df[self.df['level'] == 'ERROR'])
        warn_count = len(self.df[self.df['level'] == 'WARN'])
        info_count = len(self.df[self.df['level'] == 'INFO'])
        
        # 2. Ratios (Handy for the ML model to see proportions)
        error_ratio = error_count / total_logs if total_logs > 0 else 0
        
        # 3. Log Velocity (Logs per minute if window is 10m)
        log_velocity = total_logs / 10 

        return {
            "log_count": total_logs,
            "error_count": error_count,
            "warn_count": warn_count,
            "error_ratio": round(error_ratio, 4),
            "log_velocity": log_velocity
        }