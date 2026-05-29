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
