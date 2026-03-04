from sklearn.feature_extraction.text import TfidfVectorizer
import pandas as pd

class RCAEngine:
    def __init__(self):
        # A knowledge base mapping keywords to suggested fixes
        self.knowledge_base = {
            "database": "Check DB connection pool and latency. Possible scaling required.",
            "timeout": "Network congestion or service overload. Check timeout configurations.",
            "memory": "Possible memory leak. Check heap usage and restart service if critical.",
            "auth": "Authentication spike detected. Check for brute-force attacks or expired certificates.",
            "500": "Internal Server Error. Check application stack traces in the logs."
        }

    def analyze(self, logs_df):
        if logs_df.empty:
            return "No logs to analyze", "N/A"

        # Focus only on high-severity logs for RCA
        error_logs = logs_df[logs_df['level'].isin(['ERROR', 'WARN'])]
        if error_logs.empty:
            return "No specific error signature found", "Monitor system closely"

        # TF-IDF to find the most 'characteristic' words in this error burst
        vectorizer = TfidfVectorizer(stop_words='english', max_features=5)
        tfidf_matrix = vectorizer.fit_transform(error_logs['message'])
        
        # Get the top feature (most important word)
        feature_names = vectorizer.get_feature_names_out()
        dominant_keyword = feature_names[0] if len(feature_names) > 0 else "unknown"

        # Find a fix from our Knowledge Base
        suggestion = "General system investigation required."
        for key, fix in self.knowledge_base.items():
            if key in dominant_keyword.lower() or key in " ".join(error_logs['message']).lower():
                suggestion = fix
                dominant_keyword = key
                break

        return dominant_keyword, suggestion