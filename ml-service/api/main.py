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

# format code in main.py with Prettier (2026-05-18 18:18:37 +0530)
