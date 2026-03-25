import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import LabelEncoder, StandardScaler
import os
import joblib

def load_data(filepath):
    return pd.read_csv(filepath)

def preprocess_data(df):
    """
    Handles missing values, label encoding, and scaling.
    """
    # 1. Missing Value Handling
    # Fill numerical with median and categorical with mode
    num_cols = df.select_dtypes(include=['float64', 'int64']).columns
    cat_cols = df.select_dtypes(include=['object']).columns
    
    for col in num_cols:
        df[col] = df[col].fillna(df[col].median())
        
    for col in cat_cols:
        df[col] = df[col].fillna(df[col].mode()[0])
        
    # 2. Label Encoding for categorical columns
    label_encoders = {}
    for col in cat_cols:
        # Avoid encoding Student_ID as it's just an identifier
        if col != 'Student_ID':
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col])
            label_encoders[col] = le
            
    # Save label encoders for later Use
    os.makedirs('../models', exist_ok=True)
    joblib.dump(label_encoders, '../models/label_encoders.pkl')
    
    # 3. Feature Scaling
    # We will scale features before clustering, but keep the original values for EDA and display
    # We only apply scaling to features we intend to cluster on or use for distance metrics
    features_to_scale = ['Study_Hours_per_Week', 'Stress_Level', 'Sleep_Hours_per_Night', 'Attendance', 'Total_Score']
    
    missing_cols = [col for col in features_to_scale if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Uploaded dataset is missing required columns: {missing_cols}. Please format your CSV correctly.")
        
    scaler = StandardScaler()
    scaled_features = scaler.fit_transform(df[features_to_scale])
    
    df_scaled = pd.DataFrame(scaled_features, columns=[f"{col}_scaled" for col in features_to_scale])
    df_processed = pd.concat([df, df_scaled], axis=1)
    
    joblib.dump(scaler, '../models/scaler.pkl')
    
    return df_processed, label_encoders, scaler

def perform_eda(df, output_dir='../dashboard/assets'):
    """
    Performs Exploratory Data Analysis and saves plots.
    """
    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="whitegrid")
    
    # 1. Study_Hours_per_Week vs Total_Score
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='Study_Hours_per_Week', y='Total_Score', data=df, alpha=0.6, color='blue')
    plt.title('Study Hours per Week vs Total Score')
    plt.xlabel('Study Hours per Week')
    plt.ylabel('Total Score')
    plt.savefig(f'{output_dir}/study_vs_score.png')
    plt.close()
    
    # 2. Stress_Level vs Total_Score
    plt.figure(figsize=(10, 6))
    sns.boxplot(x='Stress_Level', y='Total_Score', data=df, palette='Reds')
    plt.title('Stress Level vs Total Score')
    plt.xlabel('Stress Level (1-10)')
    plt.ylabel('Total Score')
    plt.savefig(f'{output_dir}/stress_vs_score.png')
    plt.close()
    
    # 3. Sleep_Hours_per_Night vs Performance (Total_Score)
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='Sleep_Hours_per_Night', y='Total_Score', data=df, alpha=0.6, color='green')
    plt.title('Sleep Hours per Night vs Total Score')
    plt.xlabel('Sleep Hours per Night')
    plt.ylabel('Total Score')
    plt.savefig(f'{output_dir}/sleep_vs_score.png')
    plt.close()
    
    # 4. Attendance vs Final_Score
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='Attendance', y='Final_Score', data=df, alpha=0.6, color='purple')
    plt.title('Attendance vs Final Score')
    plt.xlabel('Attendance (%)')
    plt.ylabel('Final Score')
    plt.savefig(f'{output_dir}/attendance_vs_final.png')
    plt.close()
    print(f"EDA plots saved to {output_dir}")

def run_pipeline():
    print("Loading raw dataset...")
    # Assuming this script is run from the 'modules' directory or root
    filepath = '../dataset/student_dataset.csv'
    if not os.path.exists(filepath):
        filepath = 'dataset/student_dataset.csv'
        
    df = load_data(filepath)
    
    print("Performing EDA...")
    assets_dir = '../dashboard/assets' if os.path.exists('../dashboard') else 'dashboard/assets'
    perform_eda(df, output_dir=assets_dir)
    
    print("Preprocessing data...")
    df_processed, _, _ = preprocess_data(df)
    
    print("Saving processed dataset...")
    out_path = '../dataset/processed_dataset.csv' if os.path.exists('../dataset') else 'dataset/processed_dataset.csv'
    df_processed.to_csv(out_path, index=False)
    print(f"Processed dataset saved to {out_path}")

if __name__ == "__main__":
    run_pipeline()
