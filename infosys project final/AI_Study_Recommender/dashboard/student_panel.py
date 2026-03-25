import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import sys
import plotly.graph_objects as go

# Add parent dir to sys path so modules can be imported when running from dashboard dir
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.recommendation_engine import get_recommendation
from modules.score_predictor import predict_score, get_feature_importance
from modules.report_generator import generate_text_report, generate_report_filename

def load_models():
    """Load the trained scaler and kmeans model and features used."""
    try:
        # Check current dir, then parent, then model_4 root
        paths_to_try = [
            'models',
            '../models',
            '../../models',
            'c:/Users/aklin/OneDrive/Desktop/module_4/models'
        ]
        
        models_dir = 'models'
        for path in paths_to_try:
            if os.path.exists(os.path.join(path, 'scaler.pkl')):
                models_dir = path
                break
                
        scaler_path = os.path.join(models_dir, 'scaler.pkl')
        kmeans_path = os.path.join(models_dir, 'kmeans_model.pkl')
        features_path = os.path.join(models_dir, 'cluster_features.pkl')
        
        scaler = joblib.load(scaler_path)
        kmeans = joblib.load(kmeans_path)
        features = joblib.load(features_path)
        return scaler, kmeans, features
    except Exception as e:
        st.error(f"Error loading models: {e}")
        return None, None, None

def show_student_panel():
    st.markdown('<h1 style="font-size: 2.5rem; margin-bottom: 0;">Assess <span style="color: #8b5cf6;">Me</span></h1>', unsafe_allow_html=True)
    if 'role' not in st.session_state or st.session_state['role'] != 'student':
        st.warning("You must be logged in as a Student to view this page.")
        return

    st.markdown(f"<p style='color: #94a3b8; font-size: 1.1rem;'>Welcome, <b>{st.session_state['username']}</b>! Enter your recent study habits and performance to get personalized recommendations.</p>", unsafe_allow_html=True)

    scaler, kmeans, features = load_models()
    if scaler is None or kmeans is None:
        return

    st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
    with st.form("student_data_form"):
        st.markdown('<div class="card-title" style="margin-bottom: 20px;">Your Current Study Metrics</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        
        with col1:
            study_hours = st.number_input("Study Hours per Week", min_value=0.0, max_value=168.0, value=20.0, step=1.0)
            stress_level = st.slider("Stress Level (1-10)", min_value=1, max_value=10, value=5)
            sleep_hours = st.number_input("Sleep Hours per Night", min_value=0.0, max_value=24.0, value=7.0, step=0.5)
            
        with col2:
            attendance = st.slider("Attendance (%)", min_value=0, max_value=100, value=85)
            total_score = st.number_input("Current Total Score (%)", min_value=0.0, max_value=100.0, value=75.0, step=1.0)
            
        submit = st.form_submit_button("Get Recommendations")
    st.markdown('</div>', unsafe_allow_html=True)

    if submit or st.session_state.get('submitted'):
        st.session_state['submitted'] = True
        # Store input for other tabs
        st.session_state['current_input'] = {
            'Study_Hours_per_Week': study_hours,
            'Stress_Level': stress_level,
            'Sleep_Hours_per_Night': sleep_hours,
            'Attendance': attendance,
            'Total_Score': total_score
        }
        
        # Create a dataframe for the input
        input_data = pd.DataFrame([st.session_state['current_input']])
        
        # Scale the features
        original_features = ['Study_Hours_per_Week', 'Stress_Level', 'Sleep_Hours_per_Night', 'Attendance', 'Total_Score']
        scaled_input = scaler.transform(input_data[original_features])
        
        # Predict the cluster
        scaled_df = pd.DataFrame(scaled_input, columns=features)
        cluster_id = kmeans.predict(scaled_df)[0]
        rec = get_recommendation(cluster_id)
        st.session_state['current_rec'] = rec
        
        # Map cluster ID to badge class
        cluster_mapping = {"Focused Studier": "bp-focused", "Balanced Learner": "bp-shortburst", "Short Burst Learner": "bp-shortburst", "Distracted Learner": "bp-distracted", "Night Owl": "bp-nightowl"}
        badge_class = cluster_mapping.get(rec['Profile'], 'bp-focused')
        icon_mapped = "🎯" if "Focused" in rec['Profile'] else "🌙" if "Night" in rec['Profile'] else "⚡" if "Short" in rec['Profile'] or "Balanced" in rec['Profile'] else "🌪️"
        
        st.markdown(f"""
        <div style="background-color: rgba(16, 185, 129, 0.1); border-left: 4px solid #10b981; padding: 15px; border-radius: 8px; margin-bottom: 25px;">
            <p style="margin:0; color: #e2e8f0;">Analysis Complete! You have been identified as a <span class="badge-profile {badge_class}">{icon_mapped} {rec['Profile']}</span></p>
        </div>
        """, unsafe_allow_html=True)
        
        # Create visual tabs
        tab_rec, tab_pred, tab_radar, tab_streak, tab_chat = st.tabs([
            "📋 Analysis", "📈 Score Predictor", "🕸️ Radar Chart", "🔥 Streak", "🤖 AI Assistant"
        ])
        
        with tab_rec:
            st.markdown("<br>", unsafe_allow_html=True)
            col_rec1, col_rec2 = st.columns(2)
            with col_rec1:
                st.markdown(f'<div class="neuro-card"><div class="metric-icon-wrapper icon-blue">⏱️</div><div class="card-title">Recommended Study Hours</div><p style="color: #e2e8f0;">{rec["Recommended Study Hours"]}</p></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="neuro-card"><div class="metric-icon-wrapper icon-green">☕</div><div class="card-title">Break Pattern</div><p style="color: #e2e8f0;">{rec["Break Pattern"]}</p></div>', unsafe_allow_html=True)
            with col_rec2:
                st.markdown(f'<div class="neuro-card"><div class="metric-icon-wrapper icon-yellow">🧠</div><div class="card-title">Study Technique</div><p style="color: #e2e8f0;">{rec["Study Technique"]}</p></div>', unsafe_allow_html=True)
                st.markdown(f'<div class="neuro-card"><div class="metric-icon-wrapper icon-purple">🛏️</div><div class="card-title">Sleep Suggestion</div><p style="color: #e2e8f0;">{rec["Sleep Suggestion"]}</p></div>', unsafe_allow_html=True)
            
            # Download Report Button
            report_text = generate_text_report(st.session_state['username'], rec['Profile'], st.session_state['current_input'], rec)
            st.download_button(label="📥 Download Study Report", data=report_text, file_name=generate_report_filename(st.session_state['username']), mime="text/plain")

        with tab_pred:
            st.subheader("Interactive Score Predictor (What-If?)")
            st.markdown("Adjust the sliders below to see how changes in your habits might affect your predicted final score.")
            
            p_col1, p_col2 = st.columns([1, 1.5])
            with p_col1:
                p_study = st.slider("Target Study Hours", 0.0, 100.0, float(study_hours))
                p_stress = st.slider("Target Stress Level", 1, 10, int(stress_level))
                p_sleep = st.slider("Target Sleep Hours", 0.0, 12.0, float(sleep_hours))
                p_attendance = st.slider("Target Attendance", 0, 100, int(attendance))
            
            with p_col2:
                pred_input = {'Study_Hours_per_Week': p_study, 'Stress_Level': p_stress, 'Sleep_Hours_per_Night': p_sleep, 'Attendance': p_attendance}
                predicted_val = predict_score(pred_input)
                
                if predicted_val:
                    fig_gau = go.Figure(go.Indicator(
                        mode = "gauge+number", value = predicted_val,
                        title = {'text': "Predicted Score (%)", 'font': {'size': 20, 'color': 'white'}},
                        gauge = {'axis': {'range': [0, 100], 'tickcolor': "white"}, 'bar': {'color': "#8b5cf6"}, 'bgcolor': "rgba(255,255,255,0.05)"}
                    ))
                    fig_gau.update_layout(paper_bgcolor='rgba(0,0,0,0)', font={'color': "white"}, height=300)
                    st.plotly_chart(fig_gau, use_container_width=True)
                else:
                    st.warning("Predictor model not available. Please ensure Random Forest model is trained.")

        with tab_radar:
            st.subheader("Your Profile vs. Average")
            labels = ['Study Hours', 'Stress Level', 'Sleep Hours', 'Attendance', 'Score']
            # Simple normalization for radar chart
            s_val = [study_hours/40, stress_level/10, sleep_hours/10, attendance/100, total_score/100]
            avg_val = [0.6, 0.5, 0.7, 0.8, 0.75] # Mock averages

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(r=s_val, theta=labels, fill='toself', name='You', line_color='#8b5cf6'))
            fig_radar.add_trace(go.Scatterpolar(r=avg_val, theta=labels, fill='toself', name='Cluster Avg', line_color='#10b981'))
            fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])), showlegend=True, paper_bgcolor='rgba(0,0,0,0)', font={'color': "white"})
            st.plotly_chart(fig_radar, use_container_width=True)
            
            st.markdown("<br>", unsafe_allow_html=True)
            st.subheader("Metric Comparison Detail")
            import plotly.express as px
            comp_df = pd.DataFrame({
                'Metric': labels,
                'You': s_val,
                'Peer Average': avg_val
            }).melt(id_vars='Metric', var_name='Type', value_name='Value')
            
            fig_bar = px.bar(comp_df, x='Metric', y='Value', color='Type', barmode='group',
                             color_discrete_map={'You': '#8b5cf6', 'Peer Average': '#34d399'},
                             template="plotly_dark")
            fig_bar.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=300)
            st.plotly_chart(fig_bar, use_container_width=True)

        with tab_streak:
            st.subheader("🔥 Study Streak Tracker")
            if 'streak' not in st.session_state: st.session_state.streak = 5
            
            col_s1, col_s2 = st.columns(2)
            with col_s1:
                st.markdown(f'<div class="neuro-metric-card" style="text-align: center;"><div style="font-size: 4rem;">🔥</div><div class="metric-value-huge">{st.session_state.streak} Days</div><div class="metric-label-sub">Current Session Streak</div></div>', unsafe_allow_html=True)
            with col_s2:
                if st.button("✅ Log Today's Study Session"):
                    st.session_state.streak += 1
                    st.balloons()
                    st.rerun()
                st.info("Tip: Consistency is more important than intensity. Try to log at least 30 minutes every day!")

        with tab_chat:
            st.subheader("Chat with your AI Coach")
            if "messages" not in st.session_state:
                st.session_state.messages = [{"role": "assistant", "content": f"Hello {st.session_state['username']}! As a {rec['Profile']}, focus is your superpower. How can I help you today?"}]
            for m in st.session_state.messages:
                with st.chat_message(m["role"]): st.markdown(m["content"])
            if prompt := st.chat_input("Ask for study tips..."):
                st.chat_message("user").markdown(prompt)
                st.session_state.messages.append({"role": "user", "content": prompt})
                response = f"Great question! Since you are a {rec['Profile']}, I'd suggest focusing on {rec['Study Technique'].split('-')[0].strip()} for the best results."
                with st.chat_message("assistant"): st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
