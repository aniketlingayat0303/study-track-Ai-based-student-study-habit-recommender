import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.cluster import KMeans
import joblib
import os

def train_clustering_model(df_scaled, features):
    """
    Trains a KMeans clustering model.
    """
    kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(df_scaled[features])
    return kmeans, clusters

def visualize_clusters(df, features, clusters, output_dir='../dashboard/assets'):
    """
    Visualizes the clusters.
    """
    os.makedirs(output_dir, exist_ok=True)
    df['Cluster'] = clusters
    
    # 1. Study Hours vs Stress Level colored by Cluster
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='Study_Hours_per_Week', y='Stress_Level', hue='Cluster', palette='viridis', data=df, alpha=0.7)
    plt.title('Clusters: Study Hours vs Stress Level')
    plt.savefig(f'{output_dir}/cluster_study_vs_stress.png')
    plt.close()
    
    # 2. Total Score vs Sleep Hours
    plt.figure(figsize=(10, 6))
    sns.scatterplot(x='Total_Score', y='Sleep_Hours_per_Night', hue='Cluster', palette='viridis', data=df, alpha=0.7)
    plt.title('Clusters: Total Score vs Sleep Hours')
    plt.savefig(f'{output_dir}/cluster_score_vs_sleep.png')
    plt.close()
    
    # Analyze cluster centers on original scale to map them appropriately
    # e.g., mapping 0,1,2,3 to Focused, Balanced, Distracted, Overstressed logically
    cluster_means = df.groupby('Cluster')[['Study_Hours_per_Week', 'Stress_Level', 'Sleep_Hours_per_Night', 'Attendance', 'Total_Score']].mean()
    print("Cluster Analysis:")
    print(cluster_means)
    
    # Save the dataframe with assigned clusters
    out_path = '../dataset/clustered_dataset.csv' if os.path.exists('../dataset') else 'dataset/clustered_dataset.csv'
    df.to_csv(out_path, index=False)
    print(f"Data with clusters saved to {out_path}")

def run_clustering_pipeline():
    in_path = '../dataset/processed_dataset.csv' if os.path.exists('../dataset') else 'dataset/processed_dataset.csv'
    if not os.path.exists(in_path):
        print(f"Error: Could not find '{in_path}'. Run data_preprocessing.py first.")
        return
        
    df = pd.read_csv(in_path)
    
    features_to_cluster = [f"{col}_scaled" for col in [
        'Study_Hours_per_Week', 
        'Stress_Level', 
        'Sleep_Hours_per_Night', 
        'Attendance', 
        'Total_Score'
    ]]
    
    print("Training KMeans Model...")
    kmeans_model, clusters = train_clustering_model(df, features_to_cluster)
    
    print("Saving model...")
    model_dir = '../models' if os.path.exists('../models') else 'models'
    os.makedirs(model_dir, exist_ok=True)
    joblib.dump(kmeans_model, f'{model_dir}/kmeans_model.pkl')
    
    # Save feature names used for training
    joblib.dump(features_to_cluster, f'{model_dir}/cluster_features.pkl')
    
    print("Visualizing Clusters...")
    assets_dir = '../dashboard/assets' if os.path.exists('../dashboard') else 'dashboard/assets'
    visualize_clusters(df, features_to_cluster, clusters, output_dir=assets_dir)
    print("Clustering pipeline complete.")

if __name__ == "__main__":
    run_clustering_pipeline()
