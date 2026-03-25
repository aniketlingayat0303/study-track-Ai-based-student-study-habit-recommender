import streamlit as st
import datetime

def show_home():
    st.markdown('<h1 style="font-size: 2.5rem; margin-bottom: 0;">Student Study Recommendation <span style="color: #8b5cf6;">AI System</span></h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <p style="color: #94a3b8; font-size: 1.1rem; max-width: 800px; margin-top: 10px; margin-bottom: 30px; line-height: 1.6;">
    Our machine learning engine analyzes your study behavior patterns, clusters you with similar learners, and delivers a precision-crafted routine — not generic advice.
    </p>
    """, unsafe_allow_html=True)
    
    col_btn1, col_btn2, col_blank = st.columns([1.5, 1.5, 7])
    
    with col_btn1:
        if st.button("▷ Start My Analysis", use_container_width=True):
            st.info("Navigate to 'Assess Me' to start your analysis!")
            
    with col_btn2:
        st.markdown('<div class="btn-secondary">', unsafe_allow_html=True)
        if st.button("📊 View Analytics", use_container_width=True):
            st.info("Navigate to 'Analytics' to view insights!")
        st.markdown('</div>', unsafe_allow_html=True)
        
    st.markdown("<br><br>", unsafe_allow_html=True)
    
    # Feature Cards Row
    f1, f2, f3, f4 = st.columns(4)
    
    with f1:
        st.markdown("""
        <div class="neuro-card" style="min-height: 250px;">
            <div class="metric-icon-wrapper icon-purple" style="font-size: 1.5rem;">⬡</div>
            <div class="card-title">Behavior Clustering</div>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">K-Means ML model maps you into one of 4 learner archetypes based on your real habits.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with f2:
        st.markdown("""
        <div class="neuro-card" style="min-height: 250px;">
            <div class="metric-icon-wrapper icon-green" style="font-size: 1.5rem;">📈</div>
            <div class="card-title">Data-Driven Insights</div>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">Live analytics dashboards show feature distributions and cluster performance metrics.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with f3:
        st.markdown("""
        <div class="neuro-card" style="min-height: 250px;">
            <div class="metric-icon-wrapper icon-yellow" style="font-size: 1.5rem;">⭐</div>
            <div class="card-title">Personalized Routines</div>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">Rule-based + collaborative filtering generates schedules, tools, and session structures.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with f4:
        st.markdown("""
        <div class="neuro-card" style="min-height: 250px;">
            <div class="metric-icon-wrapper icon-blue" style="font-size: 1.5rem;">⊞</div>
            <div class="card-title">Adaptive Retraining</div>
            <p style="color: #94a3b8; font-size: 0.9rem; line-height: 1.5;">Admin panel allows uploading new data and retraining models on demand.</p>
        </div>
        """, unsafe_allow_html=True)
        
    # Bottom Stats Row
    s1, s2, s3, s4, _ = st.columns([1.5, 1.5, 1.5, 1.5, 2])
    
    with s1:
        st.markdown("""
        <div class="neuro-card" style="padding: 15px; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold; color: white;">2,956</div>
            <div style="font-size: 0.8rem; color: #94a3b8;">Students Analyzed</div>
        </div>
        """, unsafe_allow_html=True)
        
    with s2:
        st.markdown("""
        <div class="neuro-card" style="padding: 15px; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold; color: white;">4</div>
            <div style="font-size: 0.8rem; color: #94a3b8;">Learner Archetypes</div>
        </div>
        """, unsafe_allow_html=True)
        
    with s3:
        st.markdown("""
        <div class="neuro-card" style="padding: 15px; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold; color: white;">95%</div>
            <div style="font-size: 0.8rem; color: #94a3b8;">Recommendation Accuracy</div>
        </div>
        """, unsafe_allow_html=True)
        
    with s4:
        st.markdown("""
        <div class="neuro-card" style="padding: 15px; text-align: center;">
            <div style="font-size: 2rem; font-weight: bold; color: white;">4</div>
            <div style="font-size: 0.8rem; color: #94a3b8;">ML Clusters Active</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown('<h2 style="text-align: center; margin-bottom: 40px;">How It <span style="color: #8b5cf6;">Works</span></h2>', unsafe_allow_html=True)
    
    h1, h2, h3 = st.columns(3)
    
    with h1:
        st.markdown("""
        <div style="text-align: center; padding: 20px;">
            <div style="font-size: 3rem; margin-bottom: 20px;">📝</div>
            <div class="card-title">1. Input Habits</div>
            <p style="color: #94a3b8;">Provide your study hours, stress levels, and sleep patterns through our intuitive interface.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with h2:
        st.markdown("""
        <div style="text-align: center; padding: 20px;">
            <div style="font-size: 3rem; margin-bottom: 20px;">🧠</div>
            <div class="card-title">2. AI Processing</div>
            <p style="color: #94a3b8;">Our K-Means clustering algorithm maps your profile against thousands of student behavioral data points.</p>
        </div>
        """, unsafe_allow_html=True)
        
    with h3:
        st.markdown("""
        <div style="text-align: center; padding: 20px;">
            <div style="font-size: 3rem; margin-bottom: 20px;">🚀</div>
            <div class="card-title">3. Optimization</div>
            <p style="color: #94a3b8;">Receive a tailored routine, score predictions, and actionable tips to boost your academic flow.</p>
        </div>
        """, unsafe_allow_html=True)

