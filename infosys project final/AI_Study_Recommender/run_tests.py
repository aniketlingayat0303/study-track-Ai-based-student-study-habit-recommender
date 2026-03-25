import sys
import os
import pandas as pd
import numpy as np
import joblib

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.recommendation_engine import get_recommendation
from modules.score_predictor import predict_score

def test_pipeline():
    print("--- AI Study Recommender Verification ---")
    
    # 1. Test Score Predictor
    print("\n[1/2] Testing Score Predictor...")
    test_input = {
        'Study_Hours_per_Week': 25,
        'Stress_Level': 4,
        'Sleep_Hours_per_Night': 8,
        'Attendance': 90
    }
    pred = predict_score(test_input)
    if pred:
        print(f"OK: Predictor working. Predicted Score: {pred:.2f}%")
    else:
        print("Error: Predictor failed or model not found.")

    # 2. Test Recommendation Engine
    print("\n[2/2] Testing Recommendation Engine...")
    try:
        # Mock a cluster ID
        rec = get_recommendation(0)
        print(f"OK: Recommendation Engine working. Profile: {rec['Profile']}")
    except Exception as e:
        print(f"✗ Recommendation Engine failed: {e}")

    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    test_pipeline()
