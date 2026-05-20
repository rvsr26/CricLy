import joblib
import pandas as pd
import numpy as np
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os

class PredictionInput(BaseModel):
    score: int
    wickets: int
    overs: float
    target: Optional[int] = 0
    is_chase: int = 0

class PredictionOutput(BaseModel):
    team1_win_prob: float
    team2_win_prob: float

class PredictionService:
    def __init__(self, model_path: str):
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
        else:
            self.model = None
            print(f"Warning: Model not found at {model_path}")

    def predict(self, data: PredictionInput) -> PredictionOutput:
        if not self.model:
            # Fallback if model not loaded
            return PredictionOutput(team1_win_prob=0.5, team2_win_prob=0.5)
        
        crr = data.score / data.overs if data.overs > 0 else 0
        required_rr = 0
        if data.is_chase and data.target:
            overs_left = 20 - data.overs
            required_rr = (data.target - data.score) / overs_left if overs_left > 0 else 100
        
        features = pd.DataFrame([[
            data.score, data.wickets, data.overs, data.target, crr, required_rr, data.is_chase
        ]], columns=['score', 'wickets', 'overs', 'target', 'crr', 'required_rr', 'is_chase'])
        
        # XGBoost predict_proba returns [prob_loss, prob_win]
        probs = self.model.predict_proba(features)[0]
        win_prob = float(probs[1])
        
        # If is_chase = 1, win_prob is for the chasing team (team 2)
        if data.is_chase:
            return PredictionOutput(team1_win_prob=1 - win_prob, team2_win_prob=win_prob)
        else:
            # If is_chase = 0, win_prob is for batting team (team 1)
            return PredictionOutput(team1_win_prob=win_prob, team2_win_prob=1 - win_prob)

# Try multiple paths for the model
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_paths = [
    os.path.join(base_dir, 'models', 'win_predictor.joblib'),
    'ml-service/models/win_predictor.joblib',
    'models/win_predictor.joblib'
]

model_path = None
for path in model_paths:
    if os.path.exists(path):
        model_path = path
        break

app = FastAPI(title="CricPulse ML Service")
service = PredictionService(model_path or model_paths[0])

@app.post("/predict", response_model=PredictionOutput)
async def predict(data: PredictionInput):
    return service.predict(data)

@app.get("/health")
async def health():
    return {"status": "ok", "model_loaded": service.model is not None}
