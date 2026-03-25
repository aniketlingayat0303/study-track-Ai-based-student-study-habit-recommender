import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_score
from datetime import datetime, date
import warnings
import hashlib
import os
warnings.filterwarnings('ignore')

# ========================================
# PAGE CONFIGURATION
# ========================================

st.set_page_config(
    page_title="Student Performance Intelligence Dashboard",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://www.streamlit.io',
        'Report a bug': None,
        'About': "Advanced Student Analytics Platform"
    }
)

# ========================================
# CUSTOM CSS STYLING
# ========================================

st.markdown("""
<style>
    :root {
        --primary-color: #667eea;
        --secondary-color: #764ba2;
        --success-color: #10b981;
        --warning-color: #f59e0b;
        --danger-color: #ef4444;
        --light-bg: #f8f9fa;
        --dark-text: #1f2937;
    }
    
    * {
        margin: 0;
        padding: 0;
    }
    
    .main-header {
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 1rem;
        text-align: center;
    }
    
    .sub-header {
        font-size: 1.5rem;
        font-weight: 700;
        color: #1f2937;
        margin: 1.5rem 0 1rem 0;
        border-bottom: 3px solid #667eea;
        padding-bottom: 0.5rem;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f8f9fa 100%);
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #667eea;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.1);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #667eea;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #6b7280;
        margin-top: 0.5rem;
    }
    
    .success-card {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
    }
    
    .warning-card {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
    }
    
    .danger-card {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
    }
    
    .info-card {
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
    }
    
    .chart-container {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
        margin: 1rem 0;
    }
    
    .filter-panel {
        background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        margin-bottom: 1.5rem;
    }
    
    .recommendation-box {
        padding: 1.5rem;
        border-radius: 12px;
        border-left: 5px solid #667eea;
        background: #f0f4ff;
        margin: 1rem 0;
    }
    
    .performance-high {
        border-left-color: #10b981;
        background: #f0fdf4;
    }
    
    .performance-medium {
        border-left-color: #3b82f6;
        background: #f0f9ff;
    }
    
    .performance-low {
        border-left-color: #ef4444;
        background: #fef2f2;
    }
    
    .stat-row {
        display: flex;
        gap: 1rem;
        margin: 1rem 0;
    }
    
    .sidebar-title {
        font-size: 1.2rem;
        font-weight: 700;
        color: #667eea;
        margin: 1.5rem 0 1rem 0;
    }
    
    .footer {
        text-align: center;
        margin-top: 3rem;
        padding: 2rem;
        border-top: 2px solid #e5e7eb;
        color: #6b7280;
        font-size: 0.85rem;
    }
    
    .data-table {
        font-size: 0.95rem;
    }
    
    .badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    .badge-success {
        background: #d1fae5;
        color: #065f46;
    }
    
    .badge-warning {
        background: #fef3c7;
        color: #92400e;
    }
    
    .badge-danger {
        background: #fee2e2;
        color: #7f1d1d;
    }
</style>
""", unsafe_allow_html=True)

# ========================================
# DATA LOADING AND CACHING
# ========================================

@st.cache_data
def load_data():
    try:
        df = pd.read_csv("Students Performance Dataset.csv")

        # Remove Parent_Education_Level if present
        if "Parent_Education_Level" in df.columns:
            df.drop(columns=["Parent_Education_Level"], inplace=True)

        # Normalize column names to what the dashboard expects
        if "Attendance (%)" in df.columns:
            df = df.rename(columns={"Attendance (%)": "Attendance"})
        if "Study_Hours_per_Week" in df.columns:
            df = df.rename(columns={"Study_Hours_per_Week": "Study_Hours"})

        # Create a Quiz_Score column if missing (use Quizzes_Avg or Total_Score as fallback)
        if "Quiz_Score" not in df.columns:
            if "Quizzes_Avg" in df.columns:
                df["Quiz_Score"] = df["Quizzes_Avg"]
            elif "Total_Score" in df.columns:
                df["Quiz_Score"] = df["Total_Score"]

        # Ensure key numeric columns are numeric
        for col in ["Quiz_Score", "Study_Hours", "Attendance"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        return df
    except FileNotFoundError:
        st.error("Dataset not found. Please ensure 'Students Performance Dataset.csv' is in the workspace.")
        return None
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        return None

@st.cache_data
def load_study_logs():
    try:
        return pd.read_csv("student_data.csv")
    except:
        return pd.DataFrame()

# ========================================
# USER AUTHENTICATION
# ========================================

USER_DB = "users.csv"

def init_user_db():
    if not os.path.exists(USER_DB):
        df = pd.DataFrame(columns=["username", "password", "role"])
        df.to_csv(USER_DB, index=False)

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def create_user(username, password, role):
    try:
        df = pd.read_csv(USER_DB)
    except FileNotFoundError:
        init_user_db()
        df = pd.read_csv(USER_DB)
        
    if username in df["username"].values:
        return False
    new_user = pd.DataFrame([{"username": username, "password": hash_password(password), "role": role}])
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USER_DB, index=False)
    return True

def authenticate_user(username, password):
    try:
        df = pd.read_csv(USER_DB)
    except FileNotFoundError:
        init_user_db()
        df = pd.read_csv(USER_DB)
        
    user = df[(df["username"] == username) & (df["password"] == hash_password(password))]
    if not user.empty:
        return user.iloc[0]["role"]
    return None

# ========================================
# HELPER FUNCTIONS
# ========================================

def get_performance_level(score):
    if score >= 80:
        return "🟢 High"
    elif score >= 60:
        return "🟡 Medium"
    elif score >= 40:
        return "🔴 Low"
    else:
        return "⚫ Very Low"

def get_performance_color(score):
    if score >= 80:
        return "success-card"
    elif score >= 60:
        return "info-card"
    else:
        return "warning-card"

def perform_clustering(df, n_clusters=4):
    numeric_df = df.select_dtypes(include=[np.number])
    scaler = StandardScaler()
    scaled_data = scaler.fit_transform(numeric_df)
    
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(scaled_data)
    
    return clusters, kmeans, scaler

def get_cluster_recommendations(cluster, performance_level):
    recommendations = {
        0: {
            "High": "🌟 Excellent Progress! Maintain your study routine and consider peer mentoring.",
            "Medium": "📚 Good work! Focus on problem-solving and advanced topics.",
            "Low": "⚠️ Strengthen fundamentals. Increase study hours and seek help."
        },
        1: {
            "High": "🎯 Outstanding! Ready for advanced concepts and competitions.",
            "Medium": "📖 Solid foundation. Try competitive programming challenges.",
            "Low": "💪 Keep improving. Regular practice will help."
        },
        2: {
            "High": "🏆 Top performer! Share knowledge with peers.",
            "Medium": "✅ On track! Focus on weak areas.",
            "Low": "🔄 Working on it. Don't give up!"
        },
        3: {
            "High": "🚀 Exceptional work! Leadership potential.",
            "Medium": "📈 Progressing well. Keep consistency.",
            "Low": "📝 Need improvement. Develop study plan."
        }
    }
    
    cluster_idx = cluster % 4
    perf_key = "High" if performance_level == "🟢 High" else ("Medium" if "🟡" in performance_level else "Low")
    
    return recommendations.get(cluster_idx, {}).get(perf_key, "Keep improving!")

def generate_chat_response(question, df):
    question = question.lower()
    
    # Basic keyword-based responses
    if 'average' in question and 'score' in question:
        avg_score = df['Quiz_Score'].mean()
        return f"The average quiz score across all students is {avg_score:.2f}%."
    
    elif 'total' in question and 'students' in question:
        return f"There are {len(df)} students in the dataset."
    
    elif 'high' in question and 'performers' in question:
        high_count = len(df[df['Quiz_Score'] >= 80])
        return f"There are {high_count} high performers (score >= 80%) out of {len(df)} students ({high_count/len(df)*100:.1f}%)."
    
    elif 'study' in question and 'hours' in question:
        avg_hours = df['Study_Hours'].mean()
        return f"The average study hours per week is {avg_hours:.2f} hours."
    
    elif 'attendance' in question:
        avg_att = df['Attendance'].mean()
        return f"The average attendance rate is {avg_att:.2f}%."
    
    elif 'correlation' in question:
        corr = df[['Quiz_Score', 'Study_Hours']].corr().iloc[0,1]
        return f"The correlation between quiz score and study hours is {corr:.3f}."
    
    elif 'recommend' in question or 'advice' in question:
        return "Based on the data, students should focus on increasing study hours and maintaining high attendance for better performance. Consider personalized recommendations from the Study Recommendations page."
    
    elif 'cluster' in question:
        return "The system uses clustering to group similar students. Check the Student Clustering page for detailed analysis."
    
    elif 'predict' in question:
        return "The system can predict quiz scores using Linear Regression and Random Forest models. See the Advanced Analytics page for details."
    
    else:
        return "I'm here to help with questions about student performance data. Try asking about averages, correlations, recommendations, or specific metrics!"

# ========================================
# MAIN APP
# ========================================

# Initialize User DB
init_user_db()

# Session State Initialization
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.role = None

if not st.session_state.authenticated:
    st.markdown('<h1 class="main-header">🔐 Welcome to the Platform</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Login", "Sign Up"])
    
    with tab1:
        st.markdown('<h3 class="sub-header">Login</h3>', unsafe_allow_html=True)
        login_user = st.text_input("Username", key="login_user")
        login_pass = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login", use_container_width=True):
            role = authenticate_user(login_user, login_pass)
            if role:
                st.session_state.authenticated = True
                st.session_state.username = login_user
                st.session_state.role = role
                st.success(f"Logged in successfully as {role}!")
                st.rerun()
            else:
                st.error("Invalid username or password.")
                
    with tab2:
        st.markdown('<h3 class="sub-header">Sign Up</h3>', unsafe_allow_html=True)
        signup_user = st.text_input("New Username", key="signup_user")
        signup_pass = st.text_input("New Password", type="password", key="signup_pass")
        signup_role = st.selectbox("Role", ["Student", "Admin"])
        admin_secret = ""
        if signup_role == "Admin":
            admin_secret = st.text_input("Admin Secret Code", type="password", help="Required to register as an Admin")
            
        if st.button("Sign Up", use_container_width=True):
            if not signup_user or not signup_pass:
                st.error("Please fill in all fields.")
            elif signup_role == "Admin" and admin_secret != "admin123":
                st.error("Invalid Admin Secret Code.")
            else:
                success = create_user(signup_user, signup_pass, signup_role)
                if success:
                    st.success("Account created successfully! Please log in.")
                else:
                    st.error("Username already exists.")
                    
    st.stop() # Prevents the rest of the app from running

# Load data
df = load_data()

if df is None:
    st.stop()

# User Info and Logout in Sidebar
st.sidebar.markdown(f"**Logged in as:** {st.session_state.username} ({st.session_state.role})")
if st.sidebar.button("Logout"):
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.role = None
    st.rerun()

st.sidebar.markdown("---")

# Sidebar Navigation based on Role
st.sidebar.markdown('<p class="sidebar-title">🎓 NAVIGATION</p>', unsafe_allow_html=True)

all_pages = ["📊 Dashboard Overview", "📈 Advanced Analytics", "🤖 Student Clustering", 
     "📚 Study Recommendations", "⏱️ Study Tracker", "👥 Admin Panel", "🤖 AI Chat Bot"]

if st.session_state.role == "Student":
    available_pages = ["📊 Dashboard Overview", "📚 Study Recommendations", "⏱️ Study Tracker", "🤖 AI Chat Bot"]
else:
    available_pages = all_pages

page = st.sidebar.radio(
    "Select a page:",
    available_pages,
    label_visibility="collapsed"
)

st.sidebar.markdown("---")

# ========================================
# PAGE 1: DASHBOARD OVERVIEW
# ========================================

if page == "📊 Dashboard Overview":
    st.markdown('<h1 class="main-header">📊 Student Performance Intelligence Dashboard</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #6b7280; font-size: 1.1rem; margin-bottom: 2rem;">Real-time analytics and insights for academic success</p>', unsafe_allow_html=True)
    
    # Filters
    st.markdown('<h3 class="sub-header">🎯 Dashboard Filters</h3>', unsafe_allow_html=True)

    # Use dataset ranges to set sensible slider bounds
    study_min_val = int(df['Study_Hours'].min()) if 'Study_Hours' in df else 0
    study_max_val = int(df['Study_Hours'].max()) if 'Study_Hours' in df else 10
    att_min_val = int(df['Attendance'].min()) if 'Attendance' in df else 0
    att_max_val = int(df['Attendance'].max()) if 'Attendance' in df else 100

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        perf_min = st.slider("Min Quiz Score", 0, 100, 60, key="overview_perf_min")

    with col2:
        perf_max = st.slider("Max Quiz Score", 0, 100, 100, key="overview_perf_max")

    with col3:
        study_min, study_max = st.slider(
            "Study Hours Range",
            study_min_val,
            study_max_val,
            (study_min_val, min(study_min_val + 8, study_max_val)),
            step=1,
            key="overview_study"
        )

    with col4:
        att_min = st.slider("Min Attendance %", att_min_val, att_max_val, att_min_val, key="overview_att")
    
    # Apply filters
    df_filtered = df[
        (df['Quiz_Score'] >= perf_min) & 
        (df['Quiz_Score'] <= perf_max) &
        (df['Study_Hours'] >= study_min) & 
        (df['Study_Hours'] <= study_max) &
        (df['Attendance'] >= att_min)
    ]
    
    # KPI Section
    st.markdown('<h3 class="sub-header">📊 Key Performance Indicators</h3>', unsafe_allow_html=True)
    
    kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)
    
    with kpi1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Total Students</div>
            <div class="metric-value">{len(df_filtered)}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi2:
        avg_score = df_filtered['Quiz_Score'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Quiz Score</div>
            <div class="metric-value">{avg_score:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi3:
        avg_attendance = df_filtered['Attendance'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Attendance</div>
            <div class="metric-value">{avg_attendance:.1f}%</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi4:
        avg_study_hours = df_filtered['Study_Hours'].mean()
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Avg Study Hours</div>
            <div class="metric-value">{avg_study_hours:.1f}h</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi5:
        high_performers = len(df_filtered[df_filtered['Quiz_Score'] >= 80])
        st.markdown(f"""
        <div class="metric-card success-card">
            <div class="metric-label">High Performers</div>
            <div class="metric-value">{high_performers}</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi6:
        low_performers = len(df_filtered[df_filtered['Quiz_Score'] < 40])
        st.markdown(f"""
        <div class="metric-card danger-card">
            <div class="metric-label">Need Support</div>
            <div class="metric-value">{low_performers}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Distribution of Quiz Scores</h4>', unsafe_allow_html=True)
        fig_scores = px.histogram(
            df_filtered, 
            x='Quiz_Score', 
            nbins=15,
            color_discrete_sequence=['#667eea'],
            title=None,
            labels={'Quiz_Score': 'Quiz Score', 'count': 'Number of Students'}
        )
        fig_scores.update_layout(
            height=400,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11)
        )
        st.plotly_chart(fig_scores, use_container_width=True)
    
    with col2:
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Study Hours vs Quiz Score</h4>', unsafe_allow_html=True)
        fig_correlation = px.scatter(
            df_filtered,
            x='Study_Hours',
            y='Quiz_Score',
            color='Attendance',
            size='Attendance',
            hover_data=['Study_Hours', 'Quiz_Score', 'Attendance'],
            color_continuous_scale='Viridis',
            title=None
        )
        fig_correlation.update_layout(
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11)
        )
        st.plotly_chart(fig_correlation, use_container_width=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Attendance Rate Distribution</h4>', unsafe_allow_html=True)
        fig_attendance = px.box(
            df_filtered,
            y='Attendance',
            title=None,
            color_discrete_sequence=['#764ba2']
        )
        fig_attendance.update_layout(
            height=350,
            showlegend=False,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11)
        )
        st.plotly_chart(fig_attendance, use_container_width=True)
    
    with col2:
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Performance Categories</h4>', unsafe_allow_html=True)
        df_filtered['Performance'] = df_filtered['Quiz_Score'].apply(
            lambda x: 'High (80+)' if x >= 80 else ('Medium (60-79)' if x >= 60 else 'Low (<60)')
        )
        perf_counts = df_filtered['Performance'].value_counts()
        fig_perf = px.pie(
            values=perf_counts.values,
            names=perf_counts.index,
            color_discrete_sequence=['#10b981', '#3b82f6', '#ef4444'],
            title=None
        )
        fig_perf.update_layout(
            height=350,
            showlegend=True,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11)
        )
        st.plotly_chart(fig_perf, use_container_width=True)
    
    st.markdown("---")
    st.markdown(f'<p style="text-align: center; color: #6b7280; margin-top: 2rem;">Displaying {len(df_filtered)} out of {len(df)} students</p>', unsafe_allow_html=True)

# ========================================
# PAGE 2: ADVANCED ANALYTICS
# ========================================

elif page == "📈 Advanced Analytics":
    st.markdown('<h1 class="main-header">📈 Advanced Analytics & Predictions</h1>', unsafe_allow_html=True)
    
    # Sidebar controls for advanced analytics
    st.sidebar.markdown("---")
    st.sidebar.markdown('<p class="sidebar-title">⚙️ Analytics Options</p>', unsafe_allow_html=True)
    
    analysis_type = st.sidebar.selectbox(
        "Select Analysis",
        ["Correlation Matrix", "Performance Predictions", "Feature Importance", "Trend Analysis"]
    )
    
    if analysis_type == "Correlation Matrix":
        st.markdown('<h3 class="sub-header">Correlation Matrix</h3>', unsafe_allow_html=True)
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        corr_matrix = df[numeric_cols].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0, ax=ax, 
                   cbar_kws={'label': 'Correlation'}, square=True)
        ax.set_title('Feature Correlation Heatmap', fontsize=14, fontweight='bold', pad=20)
        plt.tight_layout()
        
        st.pyplot(fig)
        
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Top Correlations with Quiz Score</h4>', unsafe_allow_html=True)
        
        if 'Quiz_Score' in numeric_cols:
            quiz_corr = corr_matrix['Quiz_Score'].sort_values(ascending=False)
            quiz_corr = quiz_corr[quiz_corr.index != 'Quiz_Score']
            
            for feature, corr_val in quiz_corr.items():
                color = "🟢" if corr_val > 0.3 else ("🟡" if corr_val > 0 else "🔴")
                st.markdown(f"{color} **{feature}**: {corr_val:.3f}")
    
    elif analysis_type == "Performance Predictions":
        st.markdown('<h3 class="sub-header">Predictive Model - Quiz Score Prediction</h3>', unsafe_allow_html=True)
        
        numeric_cols = [col for col in df.select_dtypes(include=[np.number]).columns if col != 'Quiz_Score']
        
        if numeric_cols and 'Quiz_Score' in df.columns:
            X = df[numeric_cols]
            y = df['Quiz_Score']
            
            # Linear Regression Model
            lr_model = LinearRegression()
            lr_scores = cross_val_score(lr_model, X, y, cv=5, scoring='r2')
            
            # Random Forest Model
            rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
            rf_scores = cross_val_score(rf_model, X, y, cv=5, scoring='r2')
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card info-card">
                    <div class="metric-label">Linear Regression R² Score</div>
                    <div class="metric-value">{lr_scores.mean():.3f}</div>
                </div>
                """, unsafe_allow_html=True)
                st.write(f"📊 Average: {lr_scores.mean():.3f} | Std Dev: {lr_scores.std():.3f}")
            
            with col2:
                st.markdown(f"""
                <div class="metric-card success-card">
                    <div class="metric-label">Random Forest R² Score</div>
                    <div class="metric-value">{rf_scores.mean():.3f}</div>
                </div>
                """, unsafe_allow_html=True)
                st.write(f"📊 Average: {rf_scores.mean():.3f} | Std Dev: {rf_scores.std():.3f}")
            
            # Feature Importance from Random Forest
            rf_model.fit(X, y)
            feature_importance = pd.DataFrame({
                'Feature': numeric_cols,
                'Importance': rf_model.feature_importances_
            }).sort_values('Importance', ascending=False)
            
            fig_importance = px.bar(
                feature_importance,
                x='Importance',
                y='Feature',
                orientation='h',
                color='Importance',
                color_continuous_scale='Viridis',
                title=None
            )
            fig_importance.update_layout(
                height=400,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=11),
                showlegend=False
            )
            
            st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Feature Importance in Predictions</h4>', unsafe_allow_html=True)
            st.plotly_chart(fig_importance, use_container_width=True)
    
    elif analysis_type == "Feature Importance":
        st.markdown('<h3 class="sub-header">Feature Importance Analysis</h3>', unsafe_allow_html=True)
        
        numeric_cols = [col for col in df.select_dtypes(include=[np.number]).columns if col != 'Quiz_Score']
        
        if numeric_cols and 'Quiz_Score' in df.columns:
            X = df[numeric_cols]
            y = df['Quiz_Score']
            
            rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
            rf_model.fit(X, y)
            
            feature_importance = pd.DataFrame({
                'Feature': numeric_cols,
                'Importance': rf_model.feature_importances_
            }).sort_values('Importance', ascending=False)
            
            fig_imp = px.bar(
                feature_importance,
                x='Feature',
                y='Importance',
                color='Importance',
                color_continuous_scale='Plasma',
                title=None
            )
            fig_imp.update_layout(
                height=400,
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font=dict(size=11)
            )
            
            st.plotly_chart(fig_imp, use_container_width=True)
            
            st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Detailed Rankings</h4>', unsafe_allow_html=True)
            
            for idx, row in feature_importance.iterrows():
                st.write(f"**{idx+1}. {row['Feature']}**: {row['Importance']:.4f}")
    
    elif analysis_type == "Trend Analysis":
        st.markdown('<h3 class="sub-header">Trend Analysis</h3>', unsafe_allow_html=True)
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        selected_feature = st.selectbox("Select feature to analyze", numeric_cols)
        
        # Create bins for trend analysis
        df_sorted = df.sort_values(selected_feature).reset_index(drop=True)
        n_bins = 5
        df_sorted['Bin'] = pd.cut(df_sorted[selected_feature], bins=n_bins, labels=[f'Tier {i+1}' for i in range(n_bins)])
        
        trend_data = df_sorted.groupby('Bin', observed=True)[numeric_cols].mean()
        
        fig_trend = px.line(
            trend_data,
            markers=True,
            title=None,
            labels={}
        )
        fig_trend.update_layout(
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11),
            hovermode='x unified'
        )
        
        st.plotly_chart(fig_trend, use_container_width=True)

# ========================================
# PAGE 3: STUDENT CLUSTERING
# ========================================

elif page == "🤖 Student Clustering":
    st.markdown('<h1 class="main-header">🤖 Intelligent Student Clustering</h1>', unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown('<p class="sidebar-title">Clustering Settings</p>', unsafe_allow_html=True)
    n_clusters = st.sidebar.slider("Number of Clusters", 2, 6, 4)
    
    st.markdown('<h3 class="sub-header">Student Segmentation Analysis</h3>', unsafe_allow_html=True)
    
    # Perform clustering
    clusters, kmeans, scaler = perform_clustering(df, n_clusters)
    df['Cluster'] = clusters
    
    # Cluster profiles
    numeric_df = df.select_dtypes(include=[np.number])
    cluster_profile = df.groupby('Cluster')[numeric_df.columns].mean()
    
    # Display cluster statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h4 style="color: #1f2937;">Cluster Distribution</h4>', unsafe_allow_html=True)
        cluster_sizes = df['Cluster'].value_counts().sort_index()
        
        fig_dist = px.pie(
            values=cluster_sizes.values,
            names=[f'Cluster {i}' for i in cluster_sizes.index],
            color_discrete_sequence=['#667eea', '#764ba2', '#f59e0b', '#10b981'],
            title=None
        )
        fig_dist.update_layout(
            height=400,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(size=11)
        )
        st.plotly_chart(fig_dist, use_container_width=True)
    
    with col2:
        st.markdown('<h4 style="color: #1f2937;">Students per Cluster</h4>', unsafe_allow_html=True)
        for cluster_id in sorted(df['Cluster'].unique()):
            count = len(df[df['Cluster'] == cluster_id])
            percentage = (count / len(df)) * 100
            st.write(f"**Cluster {cluster_id}**: {count} students ({percentage:.1f}%)")
    
    # Cluster profiles visualization
    st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Cluster Profiles</h4>', unsafe_allow_html=True)
    
    fig_profile = go.Figure(data=[
        go.Scatterpolar(
            r=cluster_profile.loc[i].values,
            theta=cluster_profile.columns,
            fill='toself',
            name=f'Cluster {i}'
        ) for i in cluster_profile.index
    ])
    
    fig_profile.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, cluster_profile.max().max()])),
        showlegend=True,
        height=500,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11)
    )
    
    st.plotly_chart(fig_profile, use_container_width=True)
    
    # 3D Visualization using PCA
    st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">3D Cluster Visualization (PCA)</h4>', unsafe_allow_html=True)
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    scaler_pca = StandardScaler()
    scaled_data_pca = scaler_pca.fit_transform(df[numeric_cols])
    
    pca = PCA(n_components=3)
    pca_result = pca.fit_transform(scaled_data_pca)
    
    df_pca = pd.DataFrame({
        'PC1': pca_result[:, 0],
        'PC2': pca_result[:, 1],
        'PC3': pca_result[:, 2],
        'Cluster': df['Cluster']
    })
    
    fig_3d = px.scatter_3d(
        df_pca,
        x='PC1',
        y='PC2',
        z='PC3',
        color='Cluster',
        color_continuous_scale='Viridis',
        title=None,
        hover_data={'Cluster': True}
    )
    
    fig_3d.update_layout(
        height=600,
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=11)
    )
    
    st.plotly_chart(fig_3d, use_container_width=True)
    
    # Student sample from each cluster
    st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Sample Students from Each Cluster</h4>', unsafe_allow_html=True)
    
    for cluster_id in sorted(df['Cluster'].unique()):
        cluster_data = df[df['Cluster'] == cluster_id].head(3)
        st.markdown(f"**Cluster {cluster_id} - Sample Students:**")
        st.dataframe(cluster_data, use_container_width=True, hide_index=True)

# ========================================
# PAGE 4: STUDY RECOMMENDATIONS
# ========================================

elif page == "📚 Study Recommendations":
    st.markdown('<h1 class="main-header">📚 AI-Powered Study Recommendations</h1>', unsafe_allow_html=True)
    
    st.sidebar.markdown("---")
    st.sidebar.markdown('<p class="sidebar-title">Student Selection</p>', unsafe_allow_html=True)
    
    # Perform clustering for recommendations
    clusters_rec, _, _ = perform_clustering(df, n_clusters=4)
    df['Cluster'] = clusters_rec
    df['Performance'] = df['Quiz_Score'].apply(lambda x: "High" if x >= 80 else ("Medium" if x >= 60 else "Low"))
    
    # Student selection
    student_id = st.sidebar.number_input("Student ID", min_value=0, max_value=len(df)-1, value=0)
    
    if student_id < len(df):
        student = df.iloc[student_id]
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card info-card">
                <div class="metric-label">Student Information</div>
                <div style="color: white; margin-top: 0.5rem;">
                    <strong>ID:</strong> {student_id}<br>
                    <strong>Quiz Score:</strong> {student['Quiz_Score']:.1f}%<br>
                    <strong>Study Hours:</strong> {student['Study_Hours']:.1f}h/week<br>
                    <strong>Attendance:</strong> {student['Attendance']:.1f}%
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            performance = student['Performance']
            cluster = student['Cluster']
            
            if performance == "High":
                card_class = "success-card"
            elif performance == "Medium":
                card_class = "info-card"
            else:
                card_class = "danger-card"
            
            st.markdown(f"""
            <div class="metric-card {card_class}">
                <div class="metric-label">Performance Classification</div>
                <div style="color: white; margin-top: 0.5rem; font-size: 1.2rem; font-weight: bold;">
                    {get_performance_level(student['Quiz_Score'])}<br>
                    <small>Cluster: {int(cluster)}</small>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Recommendations
        st.markdown('<h3 class="sub-header">🎯 Personalized Recommendations</h3>', unsafe_allow_html=True)
        
        recommendation = get_cluster_recommendations(int(student['Cluster']), performance)
        st.markdown(f'<div class="recommendation-box">{recommendation}</div>', unsafe_allow_html=True)
        
        # Subject recommendations based on cluster
        st.markdown('<h3 class="sub-header">📖 Recommended Subject Focus</h3>', unsafe_allow_html=True)
        
        subject_recs = {
            0: ["Mathematics", "Problem Solving", "Advanced Topics"],
            1: ["Data Structures", "Algorithms", "System Design"],
            2: ["Programming", "Web Development", "Databases"],
            3: ["Machine Learning", "AI", "Cloud Computing"]
        }
        
        cluster_subjects = subject_recs[int(student['Cluster']) % 4]
        
        for i, subject in enumerate(cluster_subjects, 1):
            st.write(f"{i}. **{subject}** - Focus on strengthening this area")
        
        # Study plan
        st.markdown('<h3 class="sub-header">📅 Recommended Study Plan</h3>', unsafe_allow_html=True)
        
        study_hours = student['Study_Hours']
        
        if study_hours < 2:
            plan = "⚠️ **Increase Study Hours**: Currently studying less than recommended. Aim for 4-5 hours/day"
        elif study_hours < 5:
            plan = "✅ **Maintain Current Schedule**: Your study routine is good. Add review sessions"
        elif study_hours < 8:
            plan = "🌟 **Optimize Study Quality**: Focus on deep learning and active recall techniques"
        else:
            plan = "🚀 **Consider Peer Teaching**: You're studying extensively. Help others to solidify concepts"
        
        st.markdown(f'<div class="recommendation-box">{plan}</div>', unsafe_allow_html=True)
        
        # Progress analysis
        st.markdown('<h3 class="sub-header">📊 Performance Analysis</h3>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            avg_score = df['Quiz_Score'].mean()
            score_vs_avg = ((student['Quiz_Score'] - avg_score) / avg_score) * 100
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">vs Class Average</div>
                <div class="metric-value">{score_vs_avg:+.1f}%</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            avg_study = df['Study_Hours'].mean()
            study_vs_avg = ((student['Study_Hours'] - avg_study) / avg_study) * 100
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Study Hours vs Avg</div>
                <div class="metric-value">{study_vs_avg:+.1f}%</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            avg_att = df['Attendance'].mean()
            att_vs_avg = ((student['Attendance'] - avg_att) / avg_att) * 100
            
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">Attendance vs Avg</div>
                <div class="metric-value">{att_vs_avg:+.1f}%</div>
            </div>
            """, unsafe_allow_html=True)

# ========================================
# PAGE 5: STUDY TRACKER
# ========================================

elif page == "⏱️ Study Tracker":
    st.markdown('<h1 class="main-header">⏱️ Study Session Tracker</h1>', unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<h3 class="sub-header">📝 Log Study Session</h3>', unsafe_allow_html=True)
    
    with col2:
        tab1, tab2 = st.tabs(["Log New", "View History"])
    
    with col1:
        study_form_col1, study_form_col2 = st.columns(2)
        
        with study_form_col1:
            study_date = st.date_input("Date", value=date.today())
            study_duration = st.number_input("Study Duration (minutes)", min_value=0, max_value=480, value=60, step=5)
            study_time = st.selectbox("Study Time", ["Morning (6-12)", "Afternoon (12-18)", "Evening (18-24)", "Night (00-06)"])
        
        with study_form_col2:
            subject = st.selectbox("Subject", ["Mathematics", "Science", "Programming", "English", "History", "Other"])
            distraction = st.selectbox("Distractions", ["None 🟢", "Minimal 🟡", "Moderate 🟠", "Severe 🔴"])
            quiz_score = st.slider("Quiz/Test Score (%)", 0, 100, 50)
        
        energy_level = st.slider("Energy Level", 1, 10, 7)
        focus_level = st.slider("Focus Level", 1, 10, 7)
        notes = st.text_area("Additional Notes (optional)")
        
        col1_btn, col2_btn = st.columns(2)
        
        with col1_btn:
            if st.button("💾 Save Study Session", use_container_width=True):
                new_log = pd.DataFrame({
                    "date": [study_date],
                    "duration": [study_duration],
                    "time": [study_time],
                    "subject": [subject],
                    "distraction": [distraction],
                    "quiz_score": [quiz_score],
                    "energy": [energy_level],
                    "focus": [focus_level],
                    "notes": [notes]
                })
                
                try:
                    existing = pd.read_csv("student_data.csv")
                    combined = pd.concat([existing, new_log], ignore_index=True)
                except:
                    combined = new_log
                
                combined.to_csv("student_data.csv", index=False)
                st.success("✅ Study session saved successfully!")
    
    with tab2:
        st.markdown('<h3 class="sub-header">📊 Study History</h3>', unsafe_allow_html=True)
        
        study_logs = load_study_logs()
        
        if not study_logs.empty:
            st.dataframe(study_logs, use_container_width=True, hide_index=True)
            
            # Analytics
            st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Session Analytics</h4>', unsafe_allow_html=True)
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_duration = study_logs['duration'].sum()
                hours = total_duration // 60
                minutes = total_duration % 60
                
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Total Study Time</div>
                    <div class="metric-value">{int(hours)}h {int(minutes)}m</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                avg_duration = study_logs['duration'].mean()
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Avg Session Duration</div>
                    <div class="metric-value">{avg_duration:.0f}min</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                avg_focus = study_logs['focus'].mean()
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Avg Focus Level</div>
                    <div class="metric-value">{avg_focus:.1f}/10</div>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                avg_test = study_logs['quiz_score'].mean()
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-label">Avg Quiz Score</div>
                    <div class="metric-value">{avg_test:.1f}%</div>
                </div>
                """, unsafe_allow_html=True)
            
            # Charts
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Study Time by Subject</h4>', unsafe_allow_html=True)
                subject_time = study_logs.groupby('subject')['duration'].sum().sort_values(ascending=True)
                
                fig_subject = px.bar(
                    x=subject_time.values,
                    y=subject_time.index,
                    orientation='h',
                    color=subject_time.values,
                    color_continuous_scale='Viridis',
                    title=None
                )
                fig_subject.update_layout(
                    height=350,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(size=11),
                    showlegend=False
                )
                st.plotly_chart(fig_subject, use_container_width=True)
            
            with chart_col2:
                st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Focus vs Score</h4>', unsafe_allow_html=True)
                
                fig_focus = px.scatter(
                    study_logs,
                    x='focus',
                    y='quiz_score',
                    color='energy',
                    size='duration',
                    hover_data=['subject', 'duration'],
                    color_continuous_scale='Plasma',
                    title=None
                )
                fig_focus.update_layout(
                    height=350,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(size=11)
                )
                st.plotly_chart(fig_focus, use_container_width=True)
        else:
            st.info("📌 No study sessions logged yet. Start by logging a study session!")

# ========================================
# PAGE 6: ADMIN PANEL
# ========================================

elif page == "👥 Admin Panel":
    st.markdown('<h1 class="main-header">👥 Administration Panel</h1>', unsafe_allow_html=True)
    
    admin_tab1, admin_tab2, admin_tab3, admin_tab4, admin_tab5 = st.tabs(["📊 Data Management", "🔧 Settings", "📈 Reports", "📤 File Upload", "🧠 Model Training"])
    
    with admin_tab1:
        st.markdown('<h3 class="sub-header">📊 Data Management</h3>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown('<h4 style="color: #1f2937;">Current Dataset</h4>', unsafe_allow_html=True)
            st.write(f"**Total Students**: {len(df)}")
            st.write(f"**Total Features**: {len(df.columns)}")
            st.write(f"**Data Shape**: {df.shape}")
        
        with col2:
            st.markdown('<h4 style="color: #1f2937;">Dataset Statistics</h4>', unsafe_allow_html=True)
            st.dataframe(df.describe(), use_container_width=True)
        
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">View Full Dataset</h4>', unsafe_allow_html=True)
        
        show_rows = st.slider("Number of rows to display", 5, 100, 20)
        st.dataframe(df.head(show_rows), use_container_width=True)
        
        # Export options
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Export Data</h4>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            csv = df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv,
                file_name="student_data.csv",
                mime="text/csv"
            )
        
        with col2:
            import io
            buffer = io.BytesIO()
            with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                df.to_excel(writer, index=False)
            buffer.seek(0)
            
            st.download_button(
                label="📥 Download as Excel",
                data=buffer,
                file_name="student_data.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
    
    with admin_tab2:
        st.markdown('<h3 class="sub-header">🔧 Dashboard Settings</h3>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            theme = st.selectbox("Theme", ["Light", "Dark", "Auto"])
            charts_type = st.selectbox("Preferred Chart Type", ["Plotly", "Matplotlib", "Both"])
        
        with col2:
            data_update_freq = st.selectbox("Data Update Frequency", ["Real-time", "Hourly", "Daily"])
            notifications = st.checkbox("Enable Notifications", value=True)
        
        if st.button("💾 Save Settings"):
            st.success("✅ Settings saved successfully!")
    
    with admin_tab3:
        st.markdown('<h3 class="sub-header">📈 Generate Reports</h3>', unsafe_allow_html=True)
        
        report_type = st.selectbox(
            "Select Report Type",
            [
                "Student Performance Summary",
                "Cluster Analysis Report",
                "Study Effectiveness Report",
                "Attendance & Engagement Report"
            ]
        )
        
        if st.button("📄 Generate Report"):
            if report_type == "Student Performance Summary":
                st.markdown("### Student Performance Summary")
                st.write(f"**Analysis Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                st.write(f"**Total Students Analyzed**: {len(df)}")
                st.write(f"**Average Quiz Score**: {df['Quiz_Score'].mean():.2f}%")
                st.write(f"**Average Attendance**: {df['Attendance'].mean():.2f}%")
                st.write(f"**Average Study Hours**: {df['Study_Hours'].mean():.2f} hours/week")
                
                # Performance breakdown
                st.markdown("#### Performance Distribution")
                high = len(df[df['Quiz_Score'] >= 80])
                med = len(df[(df['Quiz_Score'] >= 60) & (df['Quiz_Score'] < 80)])
                low = len(df[df['Quiz_Score'] < 60])
                
                st.write(f"- **High Performers (80+)**: {high} students ({high/len(df)*100:.1f}%)")
                st.write(f"- **Medium Performers (60-79)**: {med} students ({med/len(df)*100:.1f}%)")
                st.write(f"- **Low Performers (<60)**: {low} students ({low/len(df)*100:.1f}%)")
            
            elif report_type == "Cluster Analysis Report":
                st.markdown("### Cluster Analysis Report")
                st.write(f"**Analysis Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                
                clusters_rep, _, _ = perform_clustering(df, n_clusters=4)
                df['Cluster_Rep'] = clusters_rep
                
                for cluster_id in sorted(df['Cluster_Rep'].unique()):
                    cluster_data = df[df['Cluster_Rep'] == cluster_id]
                    st.write(f"\n**Cluster {cluster_id}**: {len(cluster_data)} students")
                    st.write(f"- Avg Score: {cluster_data['Quiz_Score'].mean():.2f}%")
                    st.write(f"- Avg Study Hours: {cluster_data['Study_Hours'].mean():.2f}h")
                    st.write(f"- Avg Attendance: {cluster_data['Attendance'].mean():.2f}%")
            
            st.success("✅ Report generated successfully!")
    
    with admin_tab4:
        st.markdown('<h3 class="sub-header">📤 File Upload</h3>', unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("Upload a new CSV file to update the dataset", type=["csv"])
        
        if uploaded_file is not None:
            try:
                new_df = pd.read_csv(uploaded_file)
                
                # Validate required columns
                required_cols = ['Quiz_Score', 'Study_Hours', 'Attendance']
                missing_cols = [col for col in required_cols if col not in new_df.columns]
                
                if missing_cols:
                    st.error(f"Missing required columns: {', '.join(missing_cols)}. Please ensure the CSV has these columns or they can be derived.")
                else:
                    # Normalize column names if needed
                    if "Attendance (%)" in new_df.columns:
                        new_df = new_df.rename(columns={"Attendance (%)": "Attendance"})
                    if "Study_Hours_per_Week" in new_df.columns:
                        new_df = new_df.rename(columns={"Study_Hours_per_Week": "Study_Hours"})
                    
                    # Ensure numeric types
                    for col in required_cols:
                        new_df[col] = pd.to_numeric(new_df[col], errors="coerce")
                    
                    # Save to file
                    new_df.to_csv("Students Performance Dataset.csv", index=False)
                    
                    # Clear cache to reload data
                    load_data.clear()
                    
                    st.success("✅ Dataset updated successfully! Please refresh the page to see changes.")
                    st.rerun()  # Refresh to reload data
                    
            except Exception as e:
                st.error(f"Error processing file: {e}")
    
    with admin_tab5:
        st.markdown('<h3 class="sub-header">🧠 Model Training</h3>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Quick Train (Fast)", use_container_width=True):
                with st.spinner("Training models on subset..."):
                    # Quick train: use subset and fewer CV folds
                    subset_df = df.sample(min(1000, len(df)), random_state=42)
                    numeric_cols = [col for col in subset_df.select_dtypes(include=[np.number]).columns if col != 'Quiz_Score']
                    
                    if numeric_cols and 'Quiz_Score' in subset_df.columns:
                        X = subset_df[numeric_cols]
                        y = subset_df['Quiz_Score']
                        
                        lr_model = LinearRegression()
                        lr_scores = cross_val_score(lr_model, X, y, cv=3, scoring='r2')
                        
                        rf_model = RandomForestRegressor(n_estimators=50, random_state=42)
                        rf_scores = cross_val_score(rf_model, X, y, cv=3, scoring='r2')
                        
                        st.success("✅ Quick Training Complete!")
                        st.write(f"**Linear Regression R²**: {lr_scores.mean():.3f} ± {lr_scores.std():.3f}")
                        st.write(f"**Random Forest R²**: {rf_scores.mean():.3f} ± {rf_scores.std():.3f}")
                        
                        # Update global models (simplified)
                        st.session_state['lr_model'] = lr_model.fit(X, y)
                        st.session_state['rf_model'] = rf_model.fit(X, y)
                        st.session_state['feature_cols'] = numeric_cols
                        
                        st.info("Models updated. System metrics will reflect new training.")
        
        with col2:
            if st.button("🏋️ Full Train (Comprehensive)", use_container_width=True):
                with st.spinner("Training models on full dataset..."):
                    # Full train: use full data and more CV folds
                    numeric_cols = [col for col in df.select_dtypes(include=[np.number]).columns if col != 'Quiz_Score']
                    
                    if numeric_cols and 'Quiz_Score' in df.columns:
                        X = df[numeric_cols]
                        y = df['Quiz_Score']
                        
                        lr_model = LinearRegression()
                        lr_scores = cross_val_score(lr_model, X, y, cv=5, scoring='r2')
                        
                        rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
                        rf_scores = cross_val_score(rf_model, X, y, cv=5, scoring='r2')
                        
                        st.success("✅ Full Training Complete!")
                        st.write(f"**Linear Regression R²**: {lr_scores.mean():.3f} ± {lr_scores.std():.3f}")
                        st.write(f"**Random Forest R²**: {rf_scores.mean():.3f} ± {rf_scores.std():.3f}")
                        
                        # Update global models
                        st.session_state['lr_model'] = lr_model.fit(X, y)
                        st.session_state['rf_model'] = rf_model.fit(X, y)
                        st.session_state['feature_cols'] = numeric_cols
                        
                        st.info("Models updated. System metrics will reflect new training.")
        
        # Show current model status
        st.markdown('<h4 style="color: #1f2937; margin-top: 1.5rem;">Current Model Status</h4>', unsafe_allow_html=True)
        
        if 'lr_model' in st.session_state:
            st.write("✅ Models are trained and ready.")
            st.write(f"Trained on {len(st.session_state.get('feature_cols', []))} features.")
        else:
            st.warning("⚠️ Models not yet trained. Click a training button above.")

# ========================================
# PAGE 7: AI CHAT BOT
# ========================================

elif page == "🤖 AI Chat Bot":
    st.markdown('<h1 class="main-header">🤖 AI Student Assistant</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; color: #6b7280; font-size: 1.1rem; margin-bottom: 2rem;">Ask me anything about student performance, recommendations, or analytics!</p>', unsafe_allow_html=True)
    
    # Chat interface
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f"**You:** {message['content']}")
            else:
                st.markdown(f"**AI Assistant:** {message['content']}")
    
    # Input for new question
    user_input = st.text_input("Ask a question:", key="user_question")
    
    if st.button("Send", key="send_button"):
        if user_input.strip():
            # Add user message
            st.session_state.chat_history.append({'role': 'user', 'content': user_input})
            
            # Generate response
            response = generate_chat_response(user_input, df)
            st.session_state.chat_history.append({'role': 'assistant', 'content': response})
            
            st.rerun()
    
    # Clear chat
    if st.button("Clear Chat"):
        st.session_state.chat_history = []
        st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div class="footer">
    <p>🎓 Student Performance Intelligence Dashboard v2.0</p>
    <p>Advanced Analytics | Predictive Modeling | Student Insights</p>
    <p style="margin-top: 1rem; font-size: 0.8rem;">Last Updated: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
</div>
""", unsafe_allow_html=True)
