import streamlit as st
import sqlite3
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Try to import with correct filename (case-sensitive)
try:
    from user_dashboard import show_user_dashboard, show_notification_settings
    DASHBOARD_AVAILABLE = True
except ImportError as e:
    st.error(f"⚠️ Dashboard module not found: {e}")
    st.info("Please ensure 'user_dashboard.py' exists in the same folder as Login.py")
    DASHBOARD_AVAILABLE = False

# Import Main.py for admin dashboard
try:
    from Main import main as main_app
    MAIN_AVAILABLE = True
except ImportError:
    st.warning("Main.py not found - Admin dashboard unavailable")
    MAIN_AVAILABLE = False

# -----------------------------
# User Authentication
# -----------------------------
def get_user(username, password):
    try:
        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        cursor.execute(
            "SELECT username, role FROM users WHERE username=? AND password=?",
            (username, password)
        )
        user = cursor.fetchone()
        conn.close()
        return user
    except Exception as e:
        st.error(f"Database error: {e}")
        return None

# -----------------------------
# Logout
# -----------------------------
def logout():
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.role = ""
    st.session_state.current_page = "User Dashboard"
    st.rerun()

# -----------------------------
# Fallback Dashboard (if user_dashboard.py not found)
# -----------------------------
def fallback_dashboard(username):
    st.title(f"👤 Welcome, {username}!")
    st.error("⚠️ User Dashboard module not loaded")
    st.info("""
    **To fix this:**
    1. Create a file named `user_dashboard.py` in the same folder as `Login.py`
    2. Copy the user dashboard code into that file
    3. Restart the Streamlit app
    
    **File structure should be:**
    ```
    your_folder/
    ├── Login.py
    ├── user_dashboard.py  ← CREATE THIS
    ├── Main.py
    ├── users.db
    └── ...
    ```
    """)

# -----------------------------
# Main Login
# -----------------------------
def main():
    st.set_page_config(page_title="EscaLert Login", layout="wide")

    # Initialize session state
    if "logged_in" not in st.session_state:
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = ""
        st.session_state.current_page = "User Dashboard"

    # Show login page if not logged in
    if not st.session_state.logged_in:
        # Center the login form
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.title("🔐 EscaLert Login")
            st.write("Welcome! Please log in to access your dashboard.")
            st.divider()

            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")

            if st.button("Login", type="primary", use_container_width=True):
                user = get_user(username, password)
                if user:
                    st.session_state.logged_in = True
                    st.session_state.username = user[0]
                    st.session_state.role = user[1]
                    st.success(f"✅ Welcome, {user[0]} ({user[1]})!")
                    st.rerun()
                else:
                    st.error("❌ Invalid username or password.")
            
            # Show sample credentials
            with st.expander("📝 Sample Login Credentials"):
                st.write("**Admin Access:**")
                st.code("Username: admin\nPassword: admin123")
                st.write("**Engineer Access:**")
                st.code("Username: Kaven\nPassword: 1")
                st.write("**Manager Access:**")
                st.code("Username: manager\nPassword: manage2025")
    
    # Show dashboard after login
    else:
        # Sidebar with user info and navigation
        st.sidebar.title("🎯 EscaLert")
        st.sidebar.divider()
        st.sidebar.write(f"**👤 User:** {st.session_state.username}")
        st.sidebar.write(f"**🏷️ Role:** {st.session_state.role}")
        st.sidebar.divider()
        
        # Navigation menu
        st.sidebar.subheader("📊 Navigation")
        
        # Different navigation options based on role and available modules
        page_options = []
        
        if DASHBOARD_AVAILABLE:
            page_options.append("User Dashboard")
            page_options.append("⚙️ Notification Settings")
        
        if st.session_state.role in ["Admin", "Manager"] and MAIN_AVAILABLE:
            page_options.append("Admin Dashboard")
        
        if not page_options:
            page_options = ["Error - No modules available"]
        
        # Ensure current page is valid
        if st.session_state.current_page not in page_options:
            st.session_state.current_page = page_options[0]
        
        st.session_state.current_page = st.sidebar.radio(
            "Select Page",
            page_options,
            index=page_options.index(st.session_state.current_page)
        )
        
        st.sidebar.divider()
        
        # Logout button
        if st.sidebar.button("🚪 Logout", use_container_width=True):
            logout()
        
        # Display the selected page
        if st.session_state.current_page == "User Dashboard":
            if DASHBOARD_AVAILABLE:
                show_user_dashboard(st.session_state.username)
            else:
                fallback_dashboard(st.session_state.username)
        
        elif st.session_state.current_page == "⚙️ Notification Settings":
            if DASHBOARD_AVAILABLE:
                show_notification_settings(st.session_state.username)
            else:
                st.error("Notification settings module not available")
        
        elif st.session_state.current_page == "Admin Dashboard":
            if MAIN_AVAILABLE:
                main_app()
            else:
                st.error("Admin dashboard not available")
        
        else:
            st.error("⚠️ No modules available. Please check your installation.")


if __name__ == "__main__":
    main()