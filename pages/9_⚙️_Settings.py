"""Settings Page"""
import streamlit as st
from utils.db_utils import get_user_profile, save_user_profile
from config import OPENAI_API_KEY, OPENAI_MODEL
import json

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")

st.title("⚙️ Settings")
st.markdown("Manage your account settings and preferences")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

# Profile Management
st.subheader("👤 Profile Management")

if user_profile:
    st.info(f"**Current Profile:** {user_profile.get('name', 'User')} - {user_profile.get('age', 'N/A')} years old")
    if st.button("✏️ Edit Profile", use_container_width=True):
        st.switch_page("pages/2_👤_Profile_Setup.py")
else:
    st.warning("No profile found. Please complete your profile setup.")
    if st.button("➕ Create Profile", use_container_width=True):
        st.switch_page("pages/2_👤_Profile_Setup.py")

st.markdown("---")

# API Configuration
st.subheader("🔑 API Configuration")

api_key = st.text_input(
    "OpenAI API Key",
    value=OPENAI_API_KEY if OPENAI_API_KEY else "",
    type="password",
    help="Enter your OpenAI API key"
)

model = st.selectbox(
    "Model",
    ["gpt-4", "gpt-4-turbo", "gpt-3.5-turbo"],
    index=0 if OPENAI_MODEL == "gpt-4" else 1 if OPENAI_MODEL == "gpt-4-turbo" else 2
)

if st.button("💾 Save API Settings"):
    # In production, save to .env file or secure storage
    st.info("💡 API settings should be saved in your .env file. Update it manually or use environment variables.")
    st.code(f"OPENAI_API_KEY={api_key}\nOPENAI_MODEL={model}", language="bash")

st.markdown("---")

# Preferences
st.subheader("⚙️ Preferences")

col1, col2 = st.columns(2)
with col1:
    unit_system = st.radio("Unit System", ["Metric (kg, cm)", "Imperial (lbs, inches)"], index=0)
with col2:
    theme = st.selectbox("Theme", ["Light", "Dark", "Auto"], index=0)

st.markdown("---")

# Data Management
st.subheader("💾 Data Management")

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("📥 Export Data (CSV)", use_container_width=True):
        st.info("Export functionality coming soon!")

with col2:
    if st.button("📥 Export Data (JSON)", use_container_width=True):
        if user_profile:
            st.download_button(
                label="⬇️ Download JSON",
                data=json.dumps(user_profile, indent=2),
                file_name="profile_backup.json",
                mime="application/json"
            )
        else:
            st.warning("No profile to export")

with col3:
    if st.button("🗑️ Delete All Data", use_container_width=True):
        if st.checkbox("I understand this action cannot be undone"):
            st.error("Delete functionality should be implemented with proper confirmation in production.")

st.markdown("---")

# About
st.subheader("ℹ️ About")

st.info("""
**NutriAI Pro+ v1.0.0**

A comprehensive multi-agent AI wellness application that combines:
- 💪 Fitness planning
- 🍽️ Nutrition management
- 🏥 Medical insights
- 🧘 Meditation guidance
- 🕉️ Yoga practice

Built with Streamlit, LangChain, LangGraph, and FAISS.

**Privacy Policy:** Your data is stored locally in SQLite database. No data is shared with third parties.

**Disclaimer:** This application provides general wellness information only and is not a substitute for professional medical advice.
""")

