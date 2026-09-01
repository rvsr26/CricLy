import os
import pandas as pd
import numpy as np
import xgboost as xgb
import joblib
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, log_loss

import sys
import os

# Ensure ml-service is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from common.features import FEATURE_NAMES

def generate_synthetic_demo_data(num_samples=10000):
    """Generates a synthetic DEMO dataset for training."""
    print("Generating synthetic DEMO data...")
    np.random.seed(42)
    
    # Random realistic cricket scenarios
    target = np.random.randint(120, 220, num_samples)
    overs = np.random.uniform(1.0, 19.9, num_samples)
    score = (overs * np.random.uniform(5.0, 10.0, num_samples)).astype(int)
    wickets = np.random.randint(0, 10, num_samples)
    is_chase = np.random.choice([0, 1], num_samples)
    
    # Cap score at target for chases
    for i in range(num_samples):
        if is_chase[i] == 1 and score[i] >= target[i]:
            score[i] = target[i] - 1
            
    df = pd.DataFrame({
        'score': score,
        'wickets': wickets,
        'overs': overs,
        'target': target,
        'is_chase': is_chase
    })
    
    # Calculate crr and required_rr explicitly
    runs_needed = target - score
    balls_remaining = 120 - (overs * 6).astype(int)
    
    # Required RR calculation (cap at 99 for stability, set to 0 if not chasing)
    req_rr_calc = np.where(balls_remaining > 0, (runs_needed / balls_remaining) * 6, 99)
    req_rr = np.where(is_chase == 1, req_rr_calc, 0)
    
    # Current RR calculation
    curr_rr = np.where(overs > 0, score / overs, 0)
    
    df['crr'] = curr_rr
    df['required_rr'] = req_rr
    
    win_prob_synthetic = (curr_rr * 0.4) - (req_rr * 0.4) - (wickets * 1.5) + (10 if is_chase.mean() > 0.5 else 0)
    # Add noise
    win_prob_synthetic += np.random.normal(0, 2, num_samples)
    
    # Binary outcome based on threshold
    df['team1_win'] = (win_prob_synthetic > 0).astype(int)
    
    print(f"Generated {num_samples} demo records.")
    return df

def train_model():
    print("Starting Training Pipeline...")
    df = generate_synthetic_demo_data()
    
    X = df[FEATURE_NAMES]
    y = df['team1_win']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training XGBoost Classifier on DEMO data...")
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        eval_metric='logloss',
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # Evaluation
    preds = model.predict(X_test)
    probs = model.predict_proba(X_test)
    
    acc = accuracy_score(y_test, preds)
    ll = log_loss(y_test, probs)
    
    print(f"Model Evaluation (DEMO DATA) -> Accuracy: {acc:.4f} | Log Loss: {ll:.4f}")
    
    # Ensure models dir exists
    models_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../models"))
    os.makedirs(models_dir, exist_ok=True)
    
    model_path = os.path.join(models_dir, "win_predictor.joblib")
    joblib.dump(model, model_path)
    print(f"Model successfully saved to {model_path}")

if __name__ == "__main__":
    train_model()
