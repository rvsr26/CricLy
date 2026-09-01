import joblib
import pandas as pd
import numpy as np
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import sys

# Ensure we can import from common
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from common.features import FEATURE_NAMES


class PredictionInput(BaseModel):
    score: int
    wickets: int
    overs: float
    target: Optional[int] = 0
    is_chase: int = 0


class PredictionOutput(BaseModel):
    team1_win_prob: float
    team2_win_prob: float
    model_status: str = "PRODUCTION_MODEL (XGBoost)"


class PredictionService:
    def __init__(self, model_path: Optional[str]):
        if model_path and os.path.exists(model_path):
            try:
                self.model = joblib.load(model_path)
                self.status = "PRODUCTION_MODEL (XGBoost)"
                print(f"Loaded XGBoost model from {model_path}")
            except Exception as e:
                self.model = None
                self.status = "DEMO_MODEL (Heuristic_Fallback)"
                print(f"Failed to load XGBoost model from {model_path}: {e}")
        else:
            self.model = None
            self.status = "DEMO_MODEL (Heuristic_Fallback)"
            print(f"Warning: Model binary not found at {model_path}. Using heuristic engine.")

    def _heuristic_predict(self, data: PredictionInput) -> PredictionOutput:
        """Heuristic DLS-inspired win predictor when ML model binary is offline."""
        wickets_in_hand = 10 - data.wickets
        overs_left = max(0.1, 20.0 - data.overs)

        if data.is_chase and data.target and data.target > 0:
            runs_needed = data.target - data.score
            if runs_needed <= 0:
                return PredictionOutput(team1_win_prob=0.0, team2_win_prob=1.0, model_status=self.status)
            if wickets_in_hand <= 0:
                return PredictionOutput(team1_win_prob=1.0, team2_win_prob=0.0, model_status=self.status)

            req_rr = runs_needed / overs_left
            crr = data.score / data.overs if data.overs > 0 else 6.0

            # Base win probability on required run rate vs wickets in hand ratio
            resource_factor = (wickets_in_hand / 10.0) * (overs_left / 20.0)
            chase_prob = 1.0 / (1.0 + np.exp((req_rr - 8.0) * 0.4 - resource_factor * 1.5))
            chase_prob = float(np.clip(chase_prob, 0.01, 0.99))

            return PredictionOutput(
                team1_win_prob=round(1.0 - chase_prob, 4),
                team2_win_prob=round(chase_prob, 4),
                model_status=self.status
            )
        else:
            # 1st Innings heuristic
            projected_score = data.score + (wickets_in_hand * 12.0 * (overs_left / 20.0))
            par_score = 165.0
            prob = 1.0 / (1.0 + np.exp(-(projected_score - par_score) / 25.0))
            prob = float(np.clip(prob, 0.05, 0.95))

            return PredictionOutput(
                team1_win_prob=round(prob, 4),
                team2_win_prob=round(1.0 - prob, 4),
                model_status=self.status
            )

    def predict(self, data: PredictionInput) -> PredictionOutput:
        if not self.model:
            return self._heuristic_predict(data)

        try:
            crr = data.score / data.overs if data.overs > 0 else 0
            required_rr = 0
            if data.is_chase and data.target:
                overs_left = 20 - data.overs
                required_rr = (data.target - data.score) / overs_left if overs_left > 0 else 100

            feature_dict = {
                'score': data.score,
                'wickets': data.wickets,
                'overs': data.overs,
                'target': data.target,
                'crr': crr,
                'required_rr': required_rr,
                'is_chase': data.is_chase
            }
            
            # Construct DataFrame guaranteeing exact feature order
            features = pd.DataFrame([feature_dict])[FEATURE_NAMES]

            probs = self.model.predict_proba(features)[0]
            win_prob = float(probs[1])

            if data.is_chase:
                return PredictionOutput(
                    team1_win_prob=round(1 - win_prob, 4),
                    team2_win_prob=round(win_prob, 4),
                    model_status=self.status
                )
            else:
                return PredictionOutput(
                    team1_win_prob=round(win_prob, 4),
                    team2_win_prob=round(1 - win_prob, 4),
                    model_status=self.status
                )
        except Exception as e:
            print(f"XGBoost prediction error: {e}. Falling back to heuristic engine.")
            return self._heuristic_predict(data)


# Resolve model path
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
service = PredictionService(model_path)


@app.post("/predict", response_model=PredictionOutput)
async def predict(data: PredictionInput):
    return service.predict(data)


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "model_loaded": service.model is not None,
        "model_status": service.status
    }
