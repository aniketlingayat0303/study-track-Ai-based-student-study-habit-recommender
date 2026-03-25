import streamlit as st
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
import time
from datetime import date

st.set_page_config(page_title="AI Study Assistant", layout="wide")

st.title("📚 AI Study Assistant Dashboard")

# -------------------------
# DATASET UPLOAD
# -------------------------

uploaded_file = st.file_uploader("Upload Student Dataset CSV", type=["csv"])

if uploaded_file:

    df = pd.read_csv(uploaded_file)

    st.subheader("Dataset Preview")
    st.dataframe(df)

    numeric_df = df.select_dtypes(include=np.number)

# -------------------------
# CLUSTERING MODEL
# -------------------------

    scaler = StandardScaler()
    X = scaler.fit_transform(numeric_df)

    kmeans = KMeans(n_clusters=4, random_state=42)
    df["Cluster"] = kmeans.fit_predict(X)

    cluster_map = {
        0: "Low",
        1: "Average",
        2: "Medium",
        3: "High"
    }

    df["Performance"] = df["Cluster"].map(cluster_map)

    st.subheader("Student Cluster Result")
    st.dataframe(df)

# -------------------------
# STUDENT SELECTION
# -------------------------

    student = st.selectbox("Select Student ID", df.index)

    cluster = df.loc[student,"Cluster"]

    st.write("Cluster:", cluster)
    st.write("Performance:", df.loc[student,"Performance"])

# -------------------------
# SUBJECT RECOMMENDATION
# -------------------------

    st.subheader("📘 Subject Recommendation")

    if cluster == 0:
        st.error("Focus on core subjects: Maths, Programming Basics")

    elif cluster == 1:
        st.warning("Recommended: Data Structures, Networking")

    elif cluster == 2:
        st.info("Recommended: Machine Learning, AI")

    else:
        st.success("Advanced Subjects: Deep Learning, Cloud Computing")

# -------------------------
# STUDENT PROGRESS GRAPH
# -------------------------

    st.subheader("📊 Student Progress Graph")

    scores = df.loc[student, numeric_df.columns]

    plt.figure()
    scores.plot(kind="bar")
    plt.title("Subject Wise Performance")

    st.pyplot(plt)

# -------------------------
# CLUSTER COMPARISON
# -------------------------

    st.subheader("Cluster Visualization")

    plt.figure()

    plt.scatter(X[:,0], X[:,1], c=df["Cluster"])

    plt.xlabel("Feature 1")
    plt.ylabel("Feature 2")

    st.pyplot(plt)

# -------------------------
# PERFORMANCE PREDICTION
# -------------------------

    st.subheader("Expected Performance Improvement")

    current = scores.mean()

    improved = current * 1.15

    st.write("Current Score:", round(current,2))
    st.write("Expected Score:", round(improved,2))

# -------------------------
# WEEKLY STUDY SCHEDULE
# -------------------------

st.subheader("📅 Weekly Study Schedule")

days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

hours = np.random.randint(2,6,7)

schedule = pd.DataFrame({
    "Day":days,
    "Hours":hours
})

st.bar_chart(schedule.set_index("Day"))

# -------------------------
# EXAM COUNTDOWN TIMER
# -------------------------

st.subheader("📅 Exam Countdown Timer")

exam_date = st.date_input("Select Exam Date")

today = date.today()

if exam_date:

    days_left = (exam_date - today).days

    st.write("Days Left:", days_left)

# -------------------------
# POMODORO TIMER
# -------------------------

st.subheader("⏳ Pomodoro Timer")

minutes = st.slider("Select Minutes",1,60,25)

if st.button("Start Pomodoro"):

    timer = minutes * 60

    placeholder = st.empty()

    while timer:

        mins,secs = divmod(timer,60)

        placeholder.write(f"{mins:02d}:{secs:02d}")

        time.sleep(1)

        timer -= 1

    st.success("Time for Break!")

# -------------------------
# SITE BLOCKER (SUGGESTED)
# -------------------------

st.subheader("🚫 Study Time Site Blocker")

blocked_sites = [
    "facebook.com",
    "instagram.com",
    "youtube.com",
    "twitter.com"
]

st.write("Recommended Sites to Block During Study:")

for site in blocked_sites:
    st.write("❌",site)

st.info("Use Chrome Extension like 'StayFocusd' to block these sites")

# -------------------------
# FOCUS MUSIC
# -------------------------

st.subheader("🎧 Focus Music")

st.video("https://www.youtube.com/watch?v=5qap5aO4i9A")

# -------------------------
# DIGITAL NOTES
# -------------------------

st.subheader("📝 Digital Notes")

notes = st.text_area("Write Study Notes")

if st.button("Save Notes"):

    with open("notes.txt","w") as f:
        f.write(notes)

    st.success("Notes Saved")

# -------------------------
# STUDY TOOLS
# -------------------------

st.subheader("📚 Study Tools Recommendation")

tools = [
"Notion - Notes",
"Anki - Flashcards",
"Forest - Focus Timer",
"Google Calendar - Planning"
]

for t in tools:
    st.write("✔",t)

# -------------------------
# AI CHATBOT
# -------------------------

st.subheader("🤖 AI Study Chatbot")

user = st.text_input("Ask Study Question")

if user:

    if "study" in user.lower():
        st.write("Use Pomodoro technique for better focus.")

    elif "exam" in user.lower():
        st.write("Start revision early and solve previous papers.")

    elif "focus" in user.lower():
        st.write("Remove phone distractions and study in quiet place.")

    else:
        st.write("Practice daily for better improvement.")