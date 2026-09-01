import os
import sys
import pandas as pd
from fastapi.testclient import TestClient

# Ensure ml-service is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from common.features import FEATURE_NAMES
from api.main import app, service, PredictionInput

client = TestClient(app)

def test_feature_consistency():
    """Test 1: Verify training and inference use the same feature names and order."""
    expected_features = [
        'score', 'wickets', 'overs', 'target', 'crr', 'required_rr', 'is_chase'
    ]
    assert FEATURE_NAMES == expected_features, "Feature list does not match expected schema!"

def test_model_loading():
    """Test 2: Verify .joblib loads successfully."""
    assert service.model is not None, "Model failed to load!"
    assert service.status == "PRODUCTION_MODEL (XGBoost)"

def test_xgboost_inference():
    """Test 3: Verify a valid request successfully produces an XGBoost prediction."""
    data = PredictionInput(score=100, wickets=2, overs=10.0, target=180, is_chase=1)
    
    # We directly call the service to bypass FastAPI overhead for this unit test
    result = service.predict(data)
    
    assert result.model_status == "PRODUCTION_MODEL (XGBoost)", f"Fell back to heuristic! {result.model_status}"
    assert result.team1_win_prob is not None
    assert result.team2_win_prob is not None

def test_probability_validity():
    """Test 4: Verify probabilities sum to 1 and are within [0, 1]."""
    data = PredictionInput(score=100, wickets=2, overs=10.0, target=180, is_chase=1)
    result = service.predict(data)
    
    assert 0.0 <= result.team1_win_prob <= 1.0
    assert 0.0 <= result.team2_win_prob <= 1.0
    # Floating point arithmetic check
    assert abs((result.team1_win_prob + result.team2_win_prob) - 1.0) < 0.001

def test_fallback():
    """Test 5: Intentionally make the model unavailable and verify heuristic fallback."""
    # Temporarily remove model
    original_model = service.model
    original_status = service.status
    service.model = None
    service.status = "DEMO_MODEL (Heuristic_Fallback)"
    
    try:
        data = PredictionInput(score=50, wickets=5, overs=10.0, target=180, is_chase=1)
        result = service.predict(data)
        
        assert result.model_status == "DEMO_MODEL (Heuristic_Fallback)"
        # Heuristic should give team1 a very high chance since team2 is 5 wickets down for 50 chasing 180
        assert result.team1_win_prob > result.team2_win_prob
    finally:
        # Restore
        service.model = original_model
        service.status = original_status

def test_api_predict():
    """Test 6: Verify the real /predict endpoint returns successfully."""
    response = client.post(
        "/predict",
        json={
            "score": 150,
            "wickets": 3,
            "overs": 15.5,
            "target": 200,
            "is_chase": 1
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "team1_win_prob" in data
    assert "team2_win_prob" in data
    assert data["model_status"] == "PRODUCTION_MODEL (XGBoost)"
