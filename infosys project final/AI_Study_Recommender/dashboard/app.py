import streamlit as st
import os

# Import pages
from home import show_home
from login import show_login
from student_panel import show_student_panel
from admin_panel import show_admin_panel
from analytics import show_analytics
from utils.auth import check_login, logout

def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

def main():
    st.set_page_config(
        page_title="Student Study Recommendation AI System",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    css_path = os.path.join(os.path.dirname(__file__), "style.css")
    if os.path.exists(css_path):
        load_css(css_path)

    # Initialize session state variables
    check_login()

    st.sidebar.markdown('<div class="sidebar-title">🕒 Study AI System</div>', unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    # Navigation options based on auth state
    if st.session_state['logged_in']:
        if st.session_state['role'] == 'admin':
            menu = ["Home", "Assess Me", "Analytics", "Admin Panel", "Logout"]
        else:
            menu = ["Home", "Assess Me", "Logout"]
    else:
        menu = ["Home", "Login"]

    choice = st.sidebar.radio("Navigation", menu, label_visibility="collapsed")

    if choice == "Home":
        show_home()
    elif choice == "Login":
        show_login()
    elif choice == "Assess Me":
        show_student_panel()
    elif choice == "Analytics":
        show_analytics()
    elif choice == "Admin Panel":
        show_admin_panel()
    elif choice == "Logout":
        logout()
        if hasattr(st, "rerun"):
            st.rerun()
        else:
            st.experimental_rerun()

if __name__ == "__main__":
    main()
