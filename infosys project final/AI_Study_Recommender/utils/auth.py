import streamlit as st
import json
import os
import re

USERS_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'dataset', 'users.json')

def load_users():
    if not os.path.exists(USERS_FILE):
        return {"admin": {"password": "admin123", "role": "admin"}, "student": {"password": "student123", "role": "student"}}
    with open(USERS_FILE, 'r') as f:
        return json.load(f)

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=4)

def check_login():
    """
    Checks if a user is logged in.
    """
    if 'logged_in' not in st.session_state:
        st.session_state['logged_in'] = False
    if 'role' not in st.session_state:
        st.session_state['role'] = None
    if 'username' not in st.session_state:
        st.session_state['username'] = None

def authenticate(username, password):
    """
    Authentication logic returning (Success, Role).
    """
    users = load_users()
    if username in users and users[username]['password'] == password:
        return True, users[username]['role']
    return False, None

def register_user(username, password, role):
    """
    Registers a new user with advanced validation. Returns (Success, Message).
    """
    users = load_users()
    if username in users:
        return False, "Username already exists."
        
    if len(username) < 3:
        return False, "Username must be at least 3 characters long."
        
    if not re.match(r"^[a-zA-Z0-9_]+$", username):
        return False, "Username can only contain letters, numbers, and underscores."
        
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."
        
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
        
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
        
    if not re.search(r"\d", password):
        return False, "Password must contain at least one number."
        
    if not re.search(r"[@$!%*?&#^_-]", password):
        return False, "Password must contain at least one special character."
    
    users[username] = {"password": password, "role": role.lower()}
    save_users(users)
    return True, "User registered successfully! You can now log in."

def logout():
    """
    Clears the session state.
    """
    st.session_state['logged_in'] = False
    st.session_state['role'] = None
    st.session_state['username'] = None
    st.success("You have been logged out.")
