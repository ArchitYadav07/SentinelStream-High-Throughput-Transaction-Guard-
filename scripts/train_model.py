import joblib
import numpy as np
from sklearn.ensemble import IsolationForest
from pathlib import Path

# Resolve path: scripts -> S3 -> models/
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(exist_ok=True)

# Generate dummy features: [Amount, Transaction_Frequency]
X_train = np.random.rand(1000, 2) 

# Train
model = IsolationForest(n_estimators=100, contamination=0.01, random_state=42)
model.fit(X_train)

# Save safely
MODEL_PATH = MODEL_DIR / "fraud_model.joblib"
with open(MODEL_PATH, 'wb') as f:
    joblib.dump(model, f)

print(f"✅ Success! Model saved at: {MODEL_PATH}")

