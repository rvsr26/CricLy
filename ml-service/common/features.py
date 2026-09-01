# Define the exact features used by the XGBoost ML model
# This is the single source of truth for training and inference.
# Order MUST be preserved.

FEATURE_NAMES = [
    'score',
    'wickets',
    'overs',
    'target',
    'crr',
    'required_rr',
    'is_chase'
]
