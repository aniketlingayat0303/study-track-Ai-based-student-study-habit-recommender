import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
import io

def load_data(filepath=None):
    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        parent_dir = os.path.dirname(current_dir)
        dataset_dir = os.path.join(parent_dir, 'dataset')
        
        if not os.path.exists(dataset_dir):
            dataset_dir = os.path.join(os.path.dirname(parent_dir), 'dataset')
            if not os.path.exists(dataset_dir):
                dataset_dir = 'dataset'
                
        final_filepath = os.path.join(dataset_dir, 'clustered_dataset.csv')
        df = pd.read_csv(final_filepath)
        return df
    except Exception as e:
        return None

def show_admin_panel():
    st.markdown('<h1 style="font-size: 2.5rem; margin-bottom: 0;">System <span style="color: #8b5cf6;">Admin Panel</span></h1>', unsafe_allow_html=True)
    
    if 'role' not in st.session_state or st.session_state['role'] != 'admin':
        st.warning("You must be logged in as an Admin to view this page.")
        return

    st.markdown('<p style="color: #94a3b8; font-size: 1.1rem; margin-bottom: 30px;">Welcome to the Admin Dashboard. Upload new datasets, view raw data logs, and orchestrate model retraining.</p>', unsafe_allow_html=True)

    col_main, col_side = st.columns([2, 1])

    with col_main:
        st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Upload New Dataset</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Upload a CSV containing new student data to update the model.</div>', unsafe_allow_html=True)
        uploaded_file = st.file_uploader("", type=['csv'])
        if uploaded_file is not None:
            try:
                df_new = pd.read_csv(uploaded_file)
                st.success("File uploaded successfully!")
                save_path = '../dataset/student_dataset.csv' if os.path.exists('../dataset') else 'dataset/student_dataset.csv'
                df_new.to_csv(save_path, index=False)
                st.info("New dataset saved. You can now retrain the model.")
            except Exception as e: st.error(f"Error reading file {e}")
        st.markdown('</div>', unsafe_allow_html=True)

        df = load_data()
        if df is not None:
            st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">Feature Correlation Heatmap</div>', unsafe_allow_html=True)
            import plotly.express as px
            numeric_df = df.select_dtypes(include=[np.number])
            corr = numeric_df.corr()
            fig_corr = px.imshow(corr, text_auto=True, aspect="auto", color_continuous_scale='Viridis', template="plotly_dark")
            fig_corr.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', margin=dict(t=10, b=10, l=10, r=10), height=400)
            st.plotly_chart(fig_corr, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">Score Distribution by Cluster</div>', unsafe_allow_html=True)
            fig_hist = px.histogram(df, x="Total_Score", color="Cluster" if "Cluster" in df.columns else None, 
                                    marginal="box", barmode="overlay", template="plotly_dark",
                                    color_discrete_sequence=px.colors.qualitative.Pastel)
            fig_hist.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', height=350)
            st.plotly_chart(fig_hist, use_container_width=True)
            st.markdown('</div>', unsafe_allow_html=True)

            st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">Dataset Preview</div>', unsafe_allow_html=True)
            st.dataframe(df.head(10))
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(label="📥 Download Clustered Dataset (CSV)", data=csv, file_name='clustered_student_data.csv', mime='text/csv')
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.warning("No clustered dataset found. Run preprocessing and clustering modules or upload a dataset to begin.")

    with col_side:
        st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
        st.markdown('<div class="card-title">Model Management</div>', unsafe_allow_html=True)
        st.markdown('<div class="card-subtitle">Retrain the behavioral clustering model on the latest dataset.</div>', unsafe_allow_html=True)
        
        if st.button("↻ Retrain Model", use_container_width=True):
            st.info("Retraining modules...")
            try:
                import sys
                sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
                from modules.data_preprocessing import run_pipeline
                from modules.clustering_model import run_clustering_pipeline
                
                with st.spinner("Step 1: Data Preprocessing..."): run_pipeline()
                with st.spinner("Step 2: Training Clusters..."): run_clustering_pipeline()
                
                # Note: We'd also retrain Score Predictor here in a full app
                st.success("Models retrained successfully!")
                st.rerun()
            except Exception as e: st.error(f"Error: {e}")
        
        st.markdown('<div style="margin-top: 20px; font-size: 0.85rem; color: #94a3b8;"><b>Model Version:</b> 2.4.0 (Random Forest + K-Means)</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        if df is not None:
            st.markdown('<div class="neuro-card">', unsafe_allow_html=True)
            st.markdown('<div class="card-title">Global Summary</div>', unsafe_allow_html=True)
            m1, m2 = st.columns(2)
            m1.metric("Students", f"{len(df)}")
            if 'Total_Score' in df.columns: m2.metric("Avg Score", f"{df['Total_Score'].mean():.1f}%")
            
            st.markdown("---")
            if 'Stress_Level' in df.columns:
                st.write(f"**Avg Stress Level:** {df['Stress_Level'].mean():.1f}/10")
            if 'Sleep_Hours_per_Night' in df.columns:
                st.write(f"**Avg Sleep:** {df['Sleep_Hours_per_Night'].mean():.1f} hrs")
            st.markdown('</div>', unsafe_allow_html=True)

