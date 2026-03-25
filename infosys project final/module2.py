import streamlit as st
import pandas as pd
import numpy as np

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score

import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(page_title="Ultimate Student Dashboard", layout="wide")
st.title("🎓 Ultimate Student Academic Intelligence System")

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.header("⚙️ Dashboard Controls")

uploaded_file = st.sidebar.file_uploader("Upload CSV File", type=["csv"])
cluster_number = st.sidebar.slider("Number of Clusters", 2, 6, 4)

# --------------------------------------------------
# DATA
# --------------------------------------------------

if uploaded_file:
    data = pd.read_csv(uploaded_file)
else:
    np.random.seed(42)
    data = pd.DataFrame({
        "Student_ID": range(1, 201),
        "Age": np.random.randint(18, 25, 200),
        "Study_Hours_per_Week": np.random.randint(5, 40, 200),
        "Attendance_Percentage": np.random.randint(50, 100, 200),
        "Previous_Grade": np.random.randint(40, 95, 200),
        "Assignments_Completed": np.random.randint(1, 10, 200),
        "Mock_Test_Score": np.random.randint(30, 90, 200),
        "Final_Exam_Score": np.random.randint(35, 95, 200)
    })

features = [
    "Age",
    "Study_Hours_per_Week",
    "Attendance_Percentage",
    "Previous_Grade",
    "Assignments_Completed",
    "Mock_Test_Score",
    "Final_Exam_Score"
]

X = data[features]

# --------------------------------------------------
# SCALING
# --------------------------------------------------

scaler = StandardScaler()
scaled_data = scaler.fit_transform(X)

# --------------------------------------------------
# KMEANS
# --------------------------------------------------

kmeans = KMeans(n_clusters=cluster_number, random_state=42)
data["Cluster"] = kmeans.fit_predict(scaled_data)

cluster_profile = data.groupby("Cluster").mean(numeric_only=True)
avg_scores = cluster_profile["Final_Exam_Score"]

# --------------------------------------------------
# PERFORMANCE RANKING
# --------------------------------------------------

sorted_clusters = avg_scores.sort_values(ascending=False)
ranked_clusters = sorted_clusters.index.tolist()

performance_labels = {}

for idx, cluster in enumerate(ranked_clusters):
    if idx == 0:
        performance_labels[cluster] = "High"
    elif idx == 1:
        performance_labels[cluster] = "Medium"
    elif idx == 2:
        performance_labels[cluster] = "Average"
    else:
        performance_labels[cluster] = "Low"

data["Performance_Level"] = data["Cluster"].map(performance_labels)

# --------------------------------------------------
# SIDEBAR SCALE (0–10)
# --------------------------------------------------

st.sidebar.subheader("📊 Cluster Scale (0–10)")

scale_scores = 10 * (avg_scores - avg_scores.min()) / (avg_scores.max() - avg_scores.min())

for cluster in scale_scores.index:
    st.sidebar.progress(float(scale_scores[cluster] / 10))
    st.sidebar.write(f"Cluster {cluster}: {round(scale_scores[cluster],2)}/10")

sil_score = silhouette_score(scaled_data, data["Cluster"])
st.sidebar.metric("Silhouette Score", round(sil_score, 3))

# --------------------------------------------------
# PCA GRAPH WITH AXIS LABELS
# --------------------------------------------------

st.subheader("📌 PCA Cluster Visualization (X-Y Axis)")

pca = PCA(n_components=2)
pca_data = pca.fit_transform(scaled_data)

data["PCA1"] = pca_data[:, 0]
data["PCA2"] = pca_data[:, 1]

fig = px.scatter(
    data,
    x="PCA1",
    y="PCA2",
    color=data["Cluster"].astype(str),
    size="Final_Exam_Score",
    hover_data=["Student_ID", "Performance_Level"]
)

fig.update_layout(
    xaxis_title="Principal Component 1",
    yaxis_title="Principal Component 2"
)

st.plotly_chart(fig, use_container_width=True)

# --------------------------------------------------
# HIGH-MEDIUM-LOW BAR CHART
# --------------------------------------------------

st.subheader("🏆 Performance Category Distribution")

perf_count = data["Performance_Level"].value_counts()

fig_bar = px.bar(
    x=perf_count.index,
    y=perf_count.values,
    labels={"x": "Performance Level", "y": "Number of Students"},
    color=perf_count.index
)

st.plotly_chart(fig_bar, use_container_width=True)

# --------------------------------------------------
# CLUSTER PROFILE TABLE
# --------------------------------------------------

st.subheader("📊 Cluster Profile Table")
st.dataframe(cluster_profile.round(2))

# --------------------------------------------------
# RADAR CHART
# --------------------------------------------------

st.subheader("📡 Cluster Characteristics Radar")

fig2 = go.Figure()

for cluster in cluster_profile.index:
    values = cluster_profile.loc[cluster, features].tolist()
    values += values[:1]

    fig2.add_trace(go.Scatterpolar(
        r=values,
        theta=features + [features[0]],
        fill='toself',
        name=f"Cluster {cluster}"
    ))

st.plotly_chart(fig2, use_container_width=True)

# --------------------------------------------------
# PREDICTION + RECOMMENDATION
# --------------------------------------------------

st.subheader("🎯 Predict New Student")

col1, col2 = st.columns(2)

with col1:
    study = st.slider("Study Hours", 5, 40, 20)
    grade = st.slider("Previous Grade", 40, 95, 70)
    attendance = st.slider("Attendance", 50, 100, 75)
    mock = st.slider("Mock Score", 30, 90, 60)

with col2:
    age = st.slider("Age", 18, 25, 21)
    assign = st.slider("Assignments", 1, 10, 5)
    final = st.slider("Final Score", 35, 95, 65)

new_student = np.array([[age, study, attendance, grade, assign, mock, final]])
new_scaled = scaler.transform(new_student)
prediction = kmeans.predict(new_scaled)[0]

predicted_level = performance_labels[prediction]

st.success(f"Predicted Cluster: {prediction}")
st.info(f"Performance Level: {predicted_level}")

st.subheader("💡 Recommendation")

if predicted_level == "High":
    st.success("Excellent student. Maintain consistency and aim for leadership roles.")
elif predicted_level == "Medium":
    st.info("Good performance. Increase focus on weak subjects.")
elif predicted_level == "Average":
    st.warning("Needs improvement. Increase study hours and attendance.")
else:
    st.error("At risk. Immediate mentoring and structured study plan required.")

# --------------------------------------------------
# FULL DATASET
# --------------------------------------------------

st.subheader("📁 Complete Dataset")
st.dataframe(data)

# --------------------------------------------------
# INSIGHT
# --------------------------------------------------