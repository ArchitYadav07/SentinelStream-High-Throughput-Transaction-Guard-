import numpy as np
import joblib

class FraudDetector:
    def __init__(self, model_path):
        try:
            self.model = joblib.load(model_path)
        except:
            self.model = None

    def predict_anomaly(self, amount: float, txn_count_1h: int, **kwargs):
        if self.model is None:
            return False, 0.5  # Fallback
            
        # Features MUST match the order used in your training script
        # Assuming training was: [Amount, Txn_Count]
        features = np.array([[amount, txn_count_1h]])
        
        # .predict returns -1 (anomaly) or 1 (normal)
        prediction = self.model.predict(features)[0]
        
        # .decision_function returns raw anomaly score (lower is more abnormal)
        raw_score = self.model.decision_function(features)[0]
        
        # Normalize score to 0.0 - 1.0 (Higher = more suspicious)
        # Using a simple sigmoid-like mapping
        normalized_score = round(float(1 / (1 + np.exp(raw_score * 10))), 2)
        
        return (prediction == -1), normalized_score