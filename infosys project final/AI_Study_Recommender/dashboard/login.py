import streamlit as st
import sys
import os

# Add parent dir to sys path so utils can be imported when running from dashboard dir
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from utils.auth import authenticate, register_user

def show_login():
    st.title("🔐 Authentication")
    
    if st.session_state.get('logged_in'):
        st.success(f"Already logged in as {st.session_state['username']} ({st.session_state['role']}).")
        return

    # Option to pre-select based on Home page button clicks
    default_index = 0
    if 'login_role_prefilled' in st.session_state:
        if st.session_state['login_role_prefilled'] == 'Admin':
            default_index = 1

    # Center the login form using columns
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<div class="login-card">', unsafe_allow_html=True)
        tab1, tab2 = st.tabs(["Login", "Sign Up"])
        
        with tab1:
            st.markdown("### Login to Your Account")
        role_selection = st.radio("Select Role", ["Student", "Admin"], index=default_index, key="login_role")
        
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit = st.form_submit_button("Login")
            
            if submit:
                success, role = authenticate(username, password)
                
                if success and role.lower() == role_selection.lower():
                    st.session_state['logged_in'] = True
                    st.session_state['role'] = role
                    st.session_state['username'] = username
                    st.success("Login Successful!")
                    # Check if rerun is available, else fallback to experimental_rerun
                    if hasattr(st, "rerun"):
                        st.rerun()
                    else:
                        st.experimental_rerun()
                else:
                    st.error("Invalid Username, Password, or Role mismatch.")
                    
        st.caption("Hint: Default Student (student/student123), Admin (admin/admin123)")

        with tab2:
            st.markdown("### Create a New Account")
            signup_role = st.radio("Register As", ["Student", "Admin"], index=default_index, key="signup_role")
            
            with st.expander("Password Requirements", expanded=True):
                st.caption("""
                - At least **8 characters**
                - At least one **uppercase letter** (A-Z)
                - At least one **lowercase letter** (a-z)
                - At least one **number** (0-9)
                - At least one **special character** (@$!%*?&#^_-)
                """)
                
            with st.form("signup_form"):
                new_username = st.text_input("Choose Username")
                new_password = st.text_input("Choose Password", type="password")
                confirm_password = st.text_input("Confirm Password", type="password")
                signup_submit = st.form_submit_button("Sign Up")
                
                if signup_submit:
                    if new_password != confirm_password:
                        st.error("Passwords do not match!")
                else:
                        success, msg = register_user(new_username, new_password, signup_role)
                        if success:
                            st.success(msg)
                            st.toast("🎉 Account created successfully!", icon="✅")
                            st.balloons()
                        else:
                            st.error(msg)
                            
        st.markdown('</div>', unsafe_allow_html=True)
