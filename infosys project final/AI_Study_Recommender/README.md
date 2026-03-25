# AI Study Habit Recommender System

An AI-based project to analyze student academic performance and recommend personalized study habits using Machine Learning.

## Features

- **Data Preprocessing & EDA:** Handles missing values, encodes categorical data, scales features, and visualizes trends.
- **Behavior Clustering:** Groups students into categories (Focused, Balanced, Distracted, Overstressed) using KMeans clustering based on study hours, stress, sleep, attendance, and scores.
- **Recommendation Engine:** Provides personalized study plans, break patterns, study techniques, and sleep suggestions based on the student's cluster.
- **Streamlit Dashboard:** Interactive multi-page application with separate panels for Students and Admins.

## Requirements

- Python 3.8+
- Pandas
- Scikit-learn
- Matplotlib
- Seaborn
- Streamlit
- Joblib

## Installation & Setup
```bash
pip install -r requirements.txt
streamlit run dashboard/app.py
```
