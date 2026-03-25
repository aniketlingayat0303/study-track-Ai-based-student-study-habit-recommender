import joblib
import pandas as pd
import os
import numpy as np

def load_predictor_model():
    """Loads the Random Forest predictor and features used."""
    try:
        # Check current dir, then parent, then model_4 root
        paths_to_try = [
            'models/rf_predictor.pkl',
            '../models/rf_predictor.pkl',
            '../../models/rf_predictor.pkl',
            'c:/Users/aklin/OneDrive/Desktop/module_4/models/rf_predictor.pkl'
        ]
        
        predictor = None
        features = None
        
        for path in paths_to_try:
            if os.path.exists(path):
                predictor = joblib.load(path)
                # Look for features in the same directory
                feat_path = path.replace('rf_predictor.pkl', 'predictor_features.pkl')
                if os.path.exists(feat_path):
                    features = joblib.load(feat_path)
                break
        
        return predictor, features
    except Exception as e:
        print(f"Error loading predictor model: {e}")
        return None, None

def predict_score(input_data):
    """
    Predicts the total score based on input habits.
    input_data: dict or DataFrame with required features
    """
    model, features = load_predictor_model()
    if model is None or features is None:
        return None
    
    if isinstance(input_data, dict):
        df_input = pd.DataFrame([input_data])
    else:
        df_input = input_data
        
    # Ensure all required features are present
    for feat in features:
        if feat not in df_input.columns:
            # Try to map if names are slightly different
            if feat == 'Study_Hours_per_Week' and 'Study Hours' in df_input.columns:
                df_input[feat] = df_input['Study Hours']
            elif feat == 'Stress_Level' and 'Stress' in df_input.columns:
                df_input[feat] = df_input['Stress']
            elif feat == 'Sleep_Hours_per_Night' and 'Sleep' in df_input.columns:
                df_input[feat] = df_input['Sleep']
            else:
                return None
                
    prediction = model.predict(df_input[features])[0]
    return float(prediction)

def get_feature_importance():
    """Returns the feature importance from the RF model."""
    model, features = load_predictor_model()
    if model is None or features is None:
        return None
    
    importances = model.feature_importances_
    return dict(zip(features, importances))
