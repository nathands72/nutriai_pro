"""Main Streamlit application entry point"""
import streamlit as st
from database.init_db import init_database
from utils.vector_db import get_vector_db

# Initialize database on startup
@st.cache_resource
def init_app():
    """Initialize application resources"""
    init_database()
    # Initialize vector database
    try:
        vector_db = get_vector_db()
        # Build index if needed
        if not vector_db.index:
            vector_db.build_index()
    except Exception as e:
        pass
    return True

# Initialize app
if init_app():
    # Page configuration
    st.set_page_config(
        page_title="NutriAI Pro+",
        page_icon="🧘",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Sidebar
    with st.sidebar:
        st.title("🧘 NutriAI Pro+")
        st.markdown("---")
        st.markdown("### Navigation")
        st.markdown("""
        - 🏠 [Dashboard](1_🏠_Dashboard)
        - 👤 [Profile Setup](2_👤_Profile_Setup)
        - 💪 [Fitness Plan](3_💪_Fitness_Plan)
        - 🍽️ [Nutrition Hub](4_🍽️_Nutrition_Hub)
        - 🏥 [Medical Insights](5_🏥_Medical_Insights)
        - 🧘 [Meditation](6_🧘_Meditation)
        - 🕉️ [Yoga Studio](7_🕉️_Yoga_Studio)
        - 📊 [Progress](8_📊_Progress)
        - ⚙️ [Settings](9_⚙️_Settings)
        """)
        
        st.markdown("---")
        st.markdown("### About")
        st.caption("AI-Powered Holistic Wellness Platform")
        st.caption("v1.0.0")
    
    # Main content
    st.title("🧘 NutriAI Pro+")
    st.markdown("### Welcome to Your AI-Powered Wellness Journey!")
    st.markdown("""
    NutriAI Pro+ is a comprehensive wellness application that combines:
    - 💪 **Fitness Planning** - Personalized workout plans and calorie targets
    - 🍽️ **Nutrition Management** - Recipe recommendations based on available ingredients
    - 🏥 **Medical Insights** - General wellness insights from medical reports
    - 🧘 **Meditation** - Personalized meditation sessions based on your mood
    - 🕉️ **Yoga** - Custom yoga sequences for flexibility, strength, and relaxation
    
    **Get Started:**
    1. Complete your profile setup
    2. Generate your personalized fitness plan
    3. Explore nutrition recommendations
    4. Track your progress
    
    Use the sidebar to navigate to different sections of the app.
    """)
    
    # Quick links
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("👤 Setup Profile", use_container_width=True):
            st.switch_page("pages/2_👤_Profile_Setup.py")
    with col2:
        if st.button("💪 Fitness Plan", use_container_width=True):
            st.switch_page("pages/3_💪_Fitness_Plan.py")
    with col3:
        if st.button("🍽️ Nutrition", use_container_width=True):
            st.switch_page("pages/4_🍽️_Nutrition_Hub.py")
    
    st.markdown("---")
    
    # Info section
    st.info("""
    ⚠️ **Important:** This application requires an OpenAI API key to function. 
    Set it in your `.env` file or configure it in Settings.
    
    **Medical Disclaimer:** Medical insights are for informational purposes only and are NOT medical advice. 
    Always consult with healthcare professionals for medical concerns.
    """)

if __name__ == "__main__":
    pass

