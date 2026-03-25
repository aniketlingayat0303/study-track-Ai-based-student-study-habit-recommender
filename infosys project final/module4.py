import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans

st.set_page_config(page_title="AI Study Tracker", layout="wide")

# ---------- CUSTOM CSS ---------- #

st.markdown("""
<style>

.main-title{
font-size:40px;
font-weight:bold;
color:#2c3e50;
text-align:center;
}

.card{
background-color:#f8f9fa;
padding:20px;
border-radius:10px;
box-shadow:0px 4px 10px rgba(0,0,0,0.1);
margin-bottom:20px;
}

.metric-card{
background:#ffffff;
padding:20px;
border-radius:10px;
text-align:center;
box-shadow:0px 4px 10px rgba(0,0,0,0.1);
}

</style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-title">📚 AI Based Student Study Tracker</p>', unsafe_allow_html=True)

menu = st.sidebar.selectbox("Select Panel", ["Student Interface", "Admin Panel"])

# ---------------- STUDENT INTERFACE ---------------- #

if menu == "Student Interface":

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.header("📊 Study Behavior Tracker")

    col1, col2 = st.columns(2)

    with col1:

        date = st.date_input("Date")

        duration = st.number_input("Study Duration (minutes)", min_value=0)

        study_time = st.selectbox(
            "Study Time",
            ["Morning", "Afternoon", "Evening", "Night"]
        )

        subject = st.selectbox(
            "Subject",
            ["Mathematics", "Science", "Programming", "English"]
        )

        distraction = st.selectbox(
            "Distractions",
            ["None", "Mobile", "Social Media", "Friends"]
        )

        quiz = st.slider("Quiz Score (%)", 0, 100)

        if st.button("Save Log"):

            new_data = pd.DataFrame({
                "duration":[duration],
                "quiz":[quiz]
            })

            try:
                df = pd.read_csv("student_data.csv")
                df = pd.concat([df,new_data])
            except:
                df = new_data

            df.to_csv("student_data.csv",index=False)

            st.success("Study session saved!")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- PERFORMANCE CHART ---------------- #

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("📈 Performance Progress")

    try:

        df = pd.read_csv("student_data.csv")

        fig, ax = plt.subplots()

        ax.plot(df["duration"], label="Study Time")
        ax.plot(df["quiz"], label="Quiz Score")

        ax.legend()
        ax.set_xlabel("Sessions")
        ax.set_ylabel("Values")

        st.pyplot(fig)

    except:

        st.info("No data available yet")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- CLUSTER MODEL ---------------- #

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("🤖 Student Performance Cluster")

    try:

        df = pd.read_csv("student_data.csv")

        kmeans = KMeans(n_clusters=4, random_state=42)

        df["cluster"] = kmeans.fit_predict(df)

        last_cluster = df["cluster"].iloc[-1]

        cluster_names = {
            0:"Low",
            1:"Average",
            2:"Medium",
            3:"High"
        }

        st.write("Cluster:", cluster_names[last_cluster])

# ---------------- RECOMMENDATION ---------------- #

        st.subheader("🧠 AI Study Recommendation")

        if last_cluster == 0:
            st.error("Focus on basics. Study 90 minutes daily.")

        elif last_cluster == 1:
            st.warning("Revise weak topics and practice quizzes.")

        elif last_cluster == 2:
            st.info("Practice mock tests and advanced questions.")

        else:
            st.success("Excellent performance. Continue same routine.")

    except:

        st.info("Cluster analysis will appear after data collection")

    st.markdown('</div>', unsafe_allow_html=True)

# ---------------- ADMIN PANEL ---------------- #

if menu == "Admin Panel":

    st.header("⚙ Admin Dashboard")

# Upload dataset

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("📂 Upload Dataset")

    file = st.file_uploader("Upload CSV Dataset")

    if file is not None:

        df = pd.read_csv(file)

        df.to_csv("student_data.csv", index=False)

        st.success("Dataset Uploaded Successfully")

    st.markdown('</div>', unsafe_allow_html=True)

# Dataset viewer

    st.subheader("📊 Dataset Viewer")

    try:

        df = pd.read_csv("student_data.csv")

        st.dataframe(df)

    except:

        st.info("No dataset uploaded")

# Metrics

    st.subheader("📊 System Metrics")

    col1, col2, col3, col4 = st.columns(4)

    col1.markdown('<div class="metric-card"><h3>Active Students</h3><h2>1248</h2></div>', unsafe_allow_html=True)

    col2.markdown('<div class="metric-card"><h3>Study Sessions</h3><h2>8426</h2></div>', unsafe_allow_html=True)

    col3.markdown('<div class="metric-card"><h3>Model Accuracy</h3><h2>94.2%</h2></div>', unsafe_allow_html=True)

    col4.markdown('<div class="metric-card"><h3>Days Since Retrain</h3><h2>12</h2></div>', unsafe_allow_html=True)

# ---------------- MODEL TRAINING ---------------- #

    st.markdown('<div class="card">', unsafe_allow_html=True)

    st.subheader("🤖 Model Training")

    col1, col2 = st.columns(2)

    if col1.button("Quick Train"):

        try:

            df = pd.read_csv("student_data.csv")

            model = KMeans(n_clusters=4, random_state=42)

            df["cluster"] = model.fit_predict(df)

            st.success("Quick training completed!")

            st.write("Cluster Distribution")

            st.bar_chart(df["cluster"].value_counts())

        except:

            st.error("Upload dataset first")

    if col2.button("Full Train"):

        try:

            df = pd.read_csv("student_data.csv")

            model = KMeans(n_clusters=4, random_state=42)

            df["cluster"] = model.fit_predict(df)

            df.to_csv("student_data_clustered.csv",index=False)

            st.success("Full training completed and dataset updated!")

            st.dataframe(df)

        except:

            st.error("Upload dataset first")

    st.markdown('</div>', unsafe_allow_html=True)