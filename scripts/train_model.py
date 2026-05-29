import pandas as pd
import numpy as np
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib
import os

def generate_synthetic_data(num_samples=10000):
    """Generate synthetic IPL-like match data for win prediction training."""
    np.random.seed(42)
    
    data = []
    for _ in range(num_samples):
        # Features
        innings = np.random.choice([1, 2])
        overs = np.random.uniform(0, 20)
        wickets = np.random.randint(0, 11)
        
        if innings == 1:
            score = np.random.randint(0, 250)
            target = 0
            required_rr = 0
            is_chase = 0
        else:
            target = np.random.randint(120, 240)
            score = np.random.randint(0, target + 10)
            is_chase = 1
            overs_left = 20 - overs
            if overs_left > 0:
                required_rr = (target - score) / (overs_left)
            else:
                required_rr = 100 # Extremely high
        
        # Current Run Rate
        crr = score / overs if overs > 0 else 0
        
        # Label (simplified win logic)
        # Higher score, lower wickets, lower required_rr -> higher win chance
        win_score = (score / 200) - (wickets / 10) + (overs / 20)
        if innings == 2:
            win_score -= (required_rr / 12)
            
        win = 1 if win_score > 0.5 else 0
        
        data.append([score, wickets, overs, target, crr, required_rr, is_chase, win])
    
    df = pd.DataFrame(data, columns=['score', 'wickets', 'overs', 'target', 'crr', 'required_rr', 'is_chase', 'win'])
    return df

def train_model():
    print("Generating synthetic data...")
    df = generate_synthetic_data()
    
    X = df.drop('win', axis=1)
    y = df['win']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("Training XGBoost model...")
    model = xgb.XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        random_state=42,
        use_label_encoder=False,
        eval_metric='logloss'
    )
    
    model.fit(X_train, y_train)
    
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    print(f"Model Accuracy: {accuracy:.4f}")
    
    # Save model
    model_dir = os.path.join(os.path.dirname(__file__), '..', 'ml-service', 'models')
    os.makedirs(model_dir, exist_ok=True)
    model_path = os.path.join(model_dir, 'win_predictor.joblib')
    joblib.dump(model, model_path)
    print(f"Model saved to {model_path}")

if __name__ == "__main__":
    train_model()
