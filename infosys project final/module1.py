import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import cross_val_score
import warnings
warnings.filterwarnings('ignore')

# Set page configuration with custom theme
st.set_page_config(
    page_title="Advanced Student Performance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #667eea;
    }
</style>
""", unsafe_allow_html=True)

# Load dataset
@st.cache_data
def load_data():
    df = pd.read_csv("Students Performance Dataset.csv")
    if "Parent_Education_Level" in df.columns:
        df.drop(columns=["Parent_Education_Level"], inplace=True)
    return df

df = load_data()

# Sidebar filters
st.sidebar.markdown("### 🎛️ Dashboard Controls")
st.sidebar.markdown("---")

# Performance tier filter
st.sidebar.write("**Filter by Performance Level**")
perf_min = st.sidebar.slider("Min Quiz Score", 0, 100, 60)
perf_max = st.sidebar.slider("Max Quiz Score", 0, 100, 100)
df_filtered = df[(df['Quiz_Score'] >= perf_min) & (df['Quiz_Score'] <= perf_max)]

# Study hours filter
st.sidebar.write("**Filter by Study Hours**")
study_min, study_max = st.sidebar.slider("Study Hours Range", 0, 10, (1, 8), step=1)
df_filtered = df_filtered[(df_filtered['Study_Hours'] >= study_min) & (df_filtered['Study_Hours'] <= study_max)]

# Attendance filter
st.sidebar.write("**Filter by Attendance**")
att_min = st.sidebar.slider("Min Attendance %", 0, 100, 80)
df_filtered = df_filtered[df_filtered['Attendance'] >= att_min]

st.sidebar.markdown("---")
st.sidebar.write(f"📊 **Filtered Records:** {len(df_filtered)} out of {len(df)}")

# Main title
st.markdown("<h1 class='main-header'>📈 Advanced Student Performance Analytics</h1>", unsafe_allow_html=True)
st.markdown("Comprehensive intelligence dashboard with predictive insights and advanced analytics")
st.markdown("---")

# KPI Section
st.subheader("📊 Key Performance Indicators")
col1, col2, col3, col4, col5, col6 = st.columns(6)

with col1:
    st.metric(
        "Total Students",
        len(df_filtered),
        f"{len(df_filtered)-len(df)} students",
        delta_color="off"
    )

with col2:
    avg_score = df_filtered['Quiz_Score'].mean()
    st.metric("Avg Quiz Score", f"{avg_score:.1f}%", f"{avg_score-75:.1f}%")

with col3:
    std_score = df_filtered['Quiz_Score'].std()
    st.metric("Score Std Dev", f"{std_score:.2f}", "Lower is better" if std_score < 10 else "")

with col4:
    avg_study = df_filtered['Study_Hours'].mean()
    st.metric("Avg Study Hours", f"{avg_study:.1f}h", f"{avg_study-5:.1f}h")

with col5:
    avg_attendance = df_filtered['Attendance'].mean()
    st.metric("Avg Attendance", f"{avg_attendance:.1f}%", f"Good" if avg_attendance > 90 else "Fair")

with col6:
    corr_study_quiz = df_filtered['Study_Hours'].corr(df_filtered['Quiz_Score'])
    st.metric("Study-Score Corr", f"{corr_study_quiz:.3f}", "Strong" if abs(corr_study_quiz) > 0.6 else "Moderate")

st.markdown("---")

# Create tabs for different analysis sections
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📈 Core Analysis",
    "🔥 Advanced Insights",
    "🎯 Student Segmentation",
    "📊 Correlation Analysis",
    "📉 Statistical Tests",
    "🎓 Predictive Analytics"
])

# =========== TAB 1: Core Analysis ===========
with tab1:
    st.subheader("Study Time vs Quiz Scores - Advanced Visualization")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        df_sorted = df_filtered.sort_values('Study_Hours')
        
        fig, ax = plt.subplots(figsize=(12, 6))
        
        # Scatter plot
        scatter = ax.scatter(df_sorted['Study_Hours'], df_sorted['Quiz_Score'], 
                           s=100, alpha=0.6, c=df_sorted['Quiz_Score'], 
                           cmap='viridis', edgecolors='black', linewidth=1)
        
        # Regression line
        z = np.polyfit(df_sorted['Study_Hours'], df_sorted['Quiz_Score'], 1)
        p = np.poly1d(z)
        ax.plot(df_sorted['Study_Hours'], p(df_sorted['Study_Hours']), 
               "r--", linewidth=2.5, label=f'Trend: y={z[0]:.2f}x+{z[1]:.2f}')
        
        # Linear regression for R-squared
        X = df_sorted['Study_Hours'].values.reshape(-1, 1)
        y = df_sorted['Quiz_Score'].values
        model = LinearRegression()
        model.fit(X, y)
        r_squared = model.score(X, y)
        
        ax.set_title("Study Hours vs Quiz Scores with Regression Analysis", fontsize=14, fontweight='bold')
        ax.set_xlabel("Study Hours per Week", fontsize=12)
        ax.set_ylabel("Quiz Score (%)", fontsize=12)
        ax.grid(True, alpha=0.3)
        ax.legend(fontsize=11)
        
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('Quiz Score', fontsize=11)
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        col_a, col_b, col_c = st.columns(3)
        with col_a:
            st.metric("Correlation", f"{df_filtered['Study_Hours'].corr(df_filtered['Quiz_Score']):.3f}")
        with col_b:
            st.metric("R-squared", f"{r_squared:.3f}")
        with col_c:
            st.metric("Model Slope", f"{z[0]:.3f}")
    
    st.markdown("---")
    
    # Distribution analysis
    st.subheader("Score Distribution Analysis")
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(df_filtered['Quiz_Score'], bins=15, color='skyblue', edgecolor='black', alpha=0.7)
        ax.axvline(df_filtered['Quiz_Score'].mean(), color='red', linestyle='--', linewidth=2, label=f"Mean: {df_filtered['Quiz_Score'].mean():.1f}")
        ax.axvline(df_filtered['Quiz_Score'].median(), color='green', linestyle='--', linewidth=2, label=f"Median: {df_filtered['Quiz_Score'].median():.1f}")
        ax.set_title("Quiz Score Distribution", fontsize=12, fontweight='bold')
        ax.set_xlabel("Quiz Score (%)")
        ax.set_ylabel("Frequency")
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(df_filtered['Study_Hours'], bins=10, color='lightgreen', edgecolor='black', alpha=0.7)
        ax.axvline(df_filtered['Study_Hours'].mean(), color='red', linestyle='--', linewidth=2, label=f"Mean: {df_filtered['Study_Hours'].mean():.1f}")
        ax.axvline(df_filtered['Study_Hours'].median(), color='blue', linestyle='--', linewidth=2, label=f"Median: {df_filtered['Study_Hours'].median():.1f}")
        ax.set_title("Study Hours Distribution", fontsize=12, fontweight='bold')
        ax.set_xlabel("Study Hours per Week")
        ax.set_ylabel("Frequency")
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)

# =========== TAB 2: Advanced Insights ===========
with tab2:
    st.subheader("Multi-Variable Performance Analysis")
    
    col1, col2 = st.columns(2)
    
    # Violin plot
    with col1:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        # Create study hour categories
        df_filtered_copy = df_filtered.copy()
        df_filtered_copy['Study_Category'] = pd.cut(df_filtered_copy['Study_Hours'], 
                                               bins=[0, 3, 6, 9], 
                                               labels=['Light (0-3h)', 'Moderate (3-6h)', 'Intensive (6+h)'])
        
        sns.violinplot(data=df_filtered_copy, x='Study_Category', y='Quiz_Score', ax=ax, palette='muted')
        ax.set_title("Quiz Score Distribution by Study Intensity", fontsize=12, fontweight='bold')
        ax.set_xlabel("Study Intensity")
        ax.set_ylabel("Quiz Score (%)")
        plt.tight_layout()
        st.pyplot(fig)
    
    # Box plot for attendance impact
    with col2:
        fig, ax = plt.subplots(figsize=(10, 6))
        
        df_filtered_copy = df_filtered.copy()
        df_filtered_copy['Attendance_Category'] = pd.cut(df_filtered_copy['Attendance'], 
                                                    bins=[0, 85, 92, 100], 
                                                    labels=['Low (<85%)', 'Medium (85-92%)', 'High (92%+)'])
        
        sns.boxplot(data=df_filtered_copy, x='Attendance_Category', y='Quiz_Score', ax=ax, palette='Set2')
        ax.set_title("Quiz Score by Attendance Level", fontsize=12, fontweight='bold')
        ax.set_xlabel("Attendance Category")
        ax.set_ylabel("Quiz Score (%)")
        plt.tight_layout()
        st.pyplot(fig)
    
    st.markdown("---")
    
    # Study pattern analysis
    st.subheader("Study Pattern Analysis")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        study_pattern = df_filtered[['Morning_Study', 'Afternoon_Study', 'Evening_Study', 'Night_Study']].mean()
        fig, ax = plt.subplots(figsize=(8, 6))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A']
        ax.pie(study_pattern, labels=study_pattern.index, autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title("Average Study Time Distribution", fontsize=12, fontweight='bold')
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        fig, ax = plt.subplots(figsize=(8, 6))
        study_times = ['Morning', 'Afternoon', 'Evening', 'Night']
        avg_times = [
            df_filtered['Morning_Study'].mean(),
            df_filtered['Afternoon_Study'].mean(),
            df_filtered['Evening_Study'].mean(),
            df_filtered['Night_Study'].mean()
        ]
        bars = ax.barh(study_times, avg_times, color=['#FFD93D', '#FFA500', '#FF6B35', '#004E89'])
        ax.set_xlabel("Average Study Hours")
        ax.set_title("Study Time by Period", fontsize=12, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        for i, bar in enumerate(bars):
            width = bar.get_width()
            ax.text(width, bar.get_y() + bar.get_height()/2, f'{width:.1f}h', 
                   ha='left', va='center', fontweight='bold')
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col3:
        st.write("**Study Efficiency Metrics:**")
        
        # Calculate efficiency score
        df_filtered['Efficiency'] = df_filtered['Quiz_Score'] / (df_filtered['Study_Hours'] + 1)
        
        st.metric(
            "Average Efficiency Score",
            f"{df_filtered['Efficiency'].mean():.2f}",
            "Points per study hour"
        )
        
        top_efficient = df_filtered.nlargest(3, 'Efficiency')[['Student_ID', 'Study_Hours', 'Quiz_Score', 'Efficiency']]
        st.write("**Top 3 Most Efficient Students:**")
        st.dataframe(top_efficient, use_container_width=True)

# =========== TAB 3: Student Segmentation ===========
with tab3:
    st.subheader("Student Performance Clustering")
    
    # Prepare data for clustering
    X = df_filtered[['Study_Hours', 'Quiz_Score', 'Attendance', 'Previous_GPA']].copy()
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # K-means clustering
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    df_filtered['Cluster'] = kmeans.fit_predict(X_scaled)
    
    # Map clusters to meaningful names
    cluster_names = {
        0: 'Cluster A',
        1: 'Cluster B',
        2: 'Cluster C'
    }
    df_filtered['Segment'] = df_filtered['Cluster'].map(cluster_names)
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig, ax = plt.subplots(figsize=(10, 7))
        colors = ['#FF6B6B', '#4ECDC4', '#45B7D1']
        
        for cluster in sorted(df_filtered['Cluster'].unique()):
            mask = df_filtered['Cluster'] == cluster
            ax.scatter(
                df_filtered[mask]['Study_Hours'],
                df_filtered[mask]['Quiz_Score'],
                s=100, alpha=0.6, 
                label=f'{cluster_names[cluster]}',
                color=colors[cluster],
                edgecolors='black'
            )
        
        # Plot centroids
        centroids = scaler.inverse_transform(kmeans.cluster_centers_)
        ax.scatter(centroids[:, 0], centroids[:, 1], s=200, c='yellow', 
                  marker='*', edgecolors='black', linewidth=2, label='Centroids')
        
        ax.set_xlabel("Study Hours", fontsize=12)
        ax.set_ylabel("Quiz Score (%)", fontsize=12)
        ax.set_title("Student Segmentation by Study & Performance", fontsize=13, fontweight='bold')
        ax.legend()
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        # Cluster statistics
        cluster_stats = df_filtered.groupby('Segment').agg({
            'Study_Hours': 'mean',
            'Quiz_Score': 'mean',
            'Attendance': 'mean',
            'Previous_GPA': 'mean',
            'Student_ID': 'count'
        }).round(2)
        
        cluster_stats.rename(columns={'Student_ID': 'Count'}, inplace=True)
        
        st.write("**Cluster Statistics:**")
        st.dataframe(cluster_stats, use_container_width=True)
        
        st.write("**Cluster Characteristics:**")
        for cluster in sorted(df_filtered['Cluster'].unique()):
            segment_data = df_filtered[df_filtered['Cluster'] == cluster]
            with st.expander(f"{cluster_names[cluster]} ({len(segment_data)} students)"):
                st.write(f"""
                - **Avg Study Hours:** {segment_data['Study_Hours'].mean():.1f}h
                - **Avg Quiz Score:** {segment_data['Quiz_Score'].mean():.1f}%
                - **Avg Attendance:** {segment_data['Attendance'].mean():.1f}%
                - **Avg GPA:** {segment_data['Previous_GPA'].mean():.2f}
                """)

# =========== TAB 4: Correlation Analysis ===========
with tab4:
    st.subheader("Comprehensive Correlation Matrix")
    
    numeric_df = df_filtered.select_dtypes(include="number")
    corr_matrix = numeric_df.corr()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        fig, ax = plt.subplots(figsize=(12, 10))
        sns.heatmap(
            corr_matrix,
            annot=True,
            cmap="RdBu_r",
            fmt=".2f",
            linewidths=1,
            square=True,
            cbar_kws={"shrink": 0.8},
            ax=ax,
            center=0,
            vmin=-1, vmax=1,
            annot_kws={"size": 9}
        )
        
        ax.set_title("Pearson Correlation Matrix - All Variables", fontsize=14, fontweight='bold', pad=20)
        plt.xticks(rotation=45, ha='right', fontsize=10)
        plt.yticks(rotation=0, fontsize=10)
        
        plt.tight_layout()
        st.pyplot(fig)
    
    with col2:
        st.write("**Correlation with Quiz Score:**")
        quiz_corr = corr_matrix['Quiz_Score'].sort_values(ascending=False)
        
        fig, ax = plt.subplots(figsize=(6, 8))
        colors = ['green' if x > 0 else 'red' for x in quiz_corr[1:]]
        ax.barh(range(len(quiz_corr[1:])), quiz_corr[1:].values, color=colors, alpha=0.7)
        ax.set_yticks(range(len(quiz_corr[1:])))
        ax.set_yticklabels(quiz_corr[1:].index)
        ax.set_xlabel("Correlation Coefficient")
        ax.set_title("Feature Importance", fontsize=12, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        
        plt.tight_layout()
        st.pyplot(fig)
    
    st.markdown("---")
    
    # Top correlations
    st.subheader("Top Correlations Insights")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**Strongest Positive:**")
        for var, val in quiz_corr[1:4].items():
            st.write(f"• {var}: **{val:.3f}**")
    
    with col2:
        st.write("**Moderate Correlations:**")
        mid_corr = quiz_corr[(quiz_corr > -0.3) & (quiz_corr < 0.3) & (quiz_corr.index != 'Quiz_Score')]
        for var, val in mid_corr.head(3).items():
            st.write(f"• {var}: **{val:.3f}**")
    
    with col3:
        st.write("**Negative Correlations:**")
        for var, val in quiz_corr[-2:].items():
            st.write(f"• {var}: **{val:.3f}**")

# =========== TAB 5: Statistical Tests ===========
with tab5:
    st.subheader("Statistical Analysis & Hypothesis Testing")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Normality Test (Shapiro-Wilk)**")
        
        _, p_value_score = stats.shapiro(df_filtered['Quiz_Score'])
        _, p_value_study = stats.shapiro(df_filtered['Study_Hours'])
        
        st.write(f"Quiz Score p-value: **{p_value_score:.4f}**")
        if p_value_score > 0.05:
            st.write("✅ Quiz Scores are normally distributed")
        else:
            st.write("❌ Quiz Scores deviate from normal distribution")
        
        st.write(f"\nStudy Hours p-value: **{p_value_study:.4f}**")
        if p_value_study > 0.05:
            st.write("✅ Study Hours are normally distributed")
        else:
            st.write("❌ Study Hours deviate from normal distribution")
    
    with col2:
        st.write("**Correlation Significance Test**")
        
        corr_coef, p_value = stats.pearsonr(df_filtered['Study_Hours'], df_filtered['Quiz_Score'])
        
        st.write(f"Pearson r: **{corr_coef:.4f}**")
        st.write(f"p-value: **{p_value:.4f}**")
        
        if p_value < 0.05:
            st.write("✅ Correlation is statistically significant (p < 0.05)")
        else:
            st.write("❌ Correlation is NOT statistically significant")
    
    st.markdown("---")
    
    # Outlier detection
    st.subheader("Outlier Detection")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Z-score method
        z_scores = np.abs(stats.zscore(df_filtered['Quiz_Score']))
        outliers_z = df_filtered[z_scores > 3]
        
        st.write(f"**Z-Score Method (|z| > 3):**")
        st.write(f"Outliers found: {len(outliers_z)}")
        if len(outliers_z) > 0:
            st.dataframe(outliers_z[['Student_ID', 'Study_Hours', 'Quiz_Score', 'Attendance']], use_container_width=True)
    
    with col2:
        # IQR method
        Q1 = df_filtered['Quiz_Score'].quantile(0.25)
        Q3 = df_filtered['Quiz_Score'].quantile(0.75)
        IQR = Q3 - Q1
        outliers_iqr = df_filtered[(df_filtered['Quiz_Score'] < Q1 - 1.5*IQR) | (df_filtered['Quiz_Score'] > Q3 + 1.5*IQR)]
        
        st.write(f"**IQR Method:**")
        st.write(f"Outliers found: {len(outliers_iqr)}")
        if len(outliers_iqr) > 0:
            st.dataframe(outliers_iqr[['Student_ID', 'Study_Hours', 'Quiz_Score', 'Attendance']], use_container_width=True)

# =========== TAB 6: Predictive Analytics ===========
with tab6:
    st.subheader("Predictive Analytics & Forecasting")
    
    # Prepare data
    X_train = df_filtered[['Study_Hours', 'Attendance', 'Previous_GPA', 'Distraction_Level']].values
    y_train = df_filtered['Quiz_Score'].values
    
    # Train model
    rf_model = RandomForestRegressor(n_estimators=100, random_state=42)
    rf_model.fit(X_train, y_train)
    
    # Cross-validation
    cv_scores = cross_val_score(rf_model, X_train, y_train, cv=5, scoring='r2')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**Model Performance (5-Fold Cross Validation):**")
        st.metric("Average R² Score", f"{cv_scores.mean():.4f}", f"±{cv_scores.std():.4f}")
        st.metric("Min R² Score", f"{cv_scores.min():.4f}")
        st.metric("Max R² Score", f"{cv_scores.max():.4f}")
    
    with col2:
        st.write("**Feature Importance:**")
        feature_importance = pd.DataFrame({
            'Feature': ['Study_Hours', 'Attendance', 'Previous_GPA', 'Distraction_Level'],
            'Importance': rf_model.feature_importances_
        }).sort_values('Importance', ascending=False)
        
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(feature_importance['Feature'], feature_importance['Importance'], color='#667eea', alpha=0.7)
        ax.set_xlabel("Importance Score")
        ax.set_title("Feature Importance in Quiz Score Prediction", fontsize=11, fontweight='bold')
        ax.grid(axis='x', alpha=0.3)
        plt.tight_layout()
        st.pyplot(fig)
    
    st.markdown("---")
    
    st.subheader("Interactive Score Predictor")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        pred_study = st.slider("Study Hours", 0, 10, 5)
    
    with col2:
        pred_attendance = st.slider("Attendance %", 0, 100, 90)
    
    with col3:
        pred_gpa = st.slider("Previous GPA", 0.0, 4.0, 3.5, step=0.1)
    
    with col4:
        pred_distraction = st.slider("Distraction Level", 0, 3, 1)
    
    # Make prediction
    prediction = rf_model.predict([[pred_study, pred_attendance, pred_gpa, pred_distraction]])[0]
    
    st.markdown("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        if prediction >= 85:
            emoji = "🌟"
            status = "Excellent"
        elif prediction >= 75:
            emoji = "📈"
            status = "Good"
        elif prediction >= 65:
            emoji = "📊"
            status = "Fair"
        else:
            emoji = "⚠️"
            status = "Needs Improvement"
        
        st.metric(
            f"{emoji} Predicted Quiz Score",
            f"{prediction:.1f}%",
            status
        )
    
    st.markdown("---")
    
    # Recommendations
    st.subheader("📋 Personalized Recommendations")
    
    recommendations = []
    
    if pred_study < 5:
        recommendations.append("🎯 Increase study hours to at least 5-6 hours per week for better performance")
    
    if pred_attendance < 85:
        recommendations.append("📅 Improve attendance - consistent class participation is crucial for academic success")
    
    if pred_gpa < 3.0:
        recommendations.append("📚 Consider additional tutoring or study groups to strengthen foundational knowledge")
    
    if pred_distraction > 2:
        recommendations.append("🎧 Minimize distractions during study sessions - focus is key to better performance")
    
    if prediction >= 85 and pred_study >= 5 and pred_attendance >= 90:
        recommendations.append("🏆 Great work! Keep up the excellent habits - you're on track for outstanding performance!")
    
    if not recommendations:
        recommendations.append("✅ You're maintaining good study habits and attendance!")
    
    for i, rec in enumerate(recommendations, 1):
        st.write(f"{i}. {rec}")

st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; margin-top: 2rem;">
    <p><small>Advanced Student Performance Dashboard | Data Updated: February 2026</small></p>
</div>
""", unsafe_allow_html=True)