"""Yoga Studio Page"""
import streamlit as st
from utils.db_utils import get_user_profile, save_progress_log
from agents.yoga_agent import recommend_yoga_sequence

st.set_page_config(page_title="Yoga Studio", page_icon="🕉️", layout="wide")

st.title("🕉️ Yoga Studio")
st.markdown("Personalized yoga sequences for your wellness journey")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    st.stop()

# Session preferences
st.subheader("🎯 Session Preferences")

col1, col2 = st.columns(2)
with col1:
    yoga_goal = st.radio(
        "Yoga Goal",
        ["Flexibility", "Strength", "Relaxation", "Balance", "Energy"],
        horizontal=True
    )
    available_time = st.slider("Available Time (minutes)", 10, 45, 20, step=5)

with col2:
    time_of_day = st.radio(
        "Time of Day",
        ["Morning", "Afternoon", "Evening"],
        horizontal=True
    )
    physical_limitations = st.text_area(
        "Physical Limitations (optional)",
        value=user_profile.get("physical_limitations", "")
    )

if st.button("🧘 Generate Sequence", use_container_width=True):
    with st.spinner("Creating your personalized yoga sequence..."):
        try:
            sequence = recommend_yoga_sequence(
                fitness_level=user_profile.get("fitness_level", "Beginner"),
                physical_limitations=physical_limitations if physical_limitations else None,
                goal=yoga_goal,
                available_time=available_time,
                time_of_day=time_of_day
            )
            
            st.session_state.yoga_sequence = sequence
            st.success("✅ Yoga sequence generated!")
        except Exception as e:
            st.error(f"Error generating sequence: {e}")

# Display sequence
if "yoga_sequence" in st.session_state:
    sequence = st.session_state.yoga_sequence
    
    st.subheader("🧘 Today's Yoga Sequence")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### {sequence.get('sequence_name', 'Yoga Sequence')}")
        st.write(f"**Total Duration:** {sequence.get('total_duration_minutes', 0)} minutes")
        
        # Warmup
        with st.expander("🔥 Warmup", expanded=True):
            st.write(sequence.get("warmup", "No warmup specified"))
        
        # Asanas
        st.markdown("### 🧘 Asanas")
        asanas = sequence.get("asanas", [])
        
        for i, asana in enumerate(asanas[:10], 1):  # Limit display
            with st.expander(f"{i}. {asana.get('english_name', 'Pose')} ({asana.get('sanskrit_name', '')})"):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.write(f"**Duration:** {asana.get('duration_seconds', 0)} seconds")
                    st.write("**Instructions:**")
                    st.write(asana.get("instructions", ""))
                    st.write(f"**Breathing:** {asana.get('breathing', 'N/A')}")
                    
                    if asana.get("modifications"):
                        st.info(f"**Modifications:** {asana.get('modifications')}")
                
                with col2:
                    st.write("**Benefits:**")
                    for benefit in asana.get("benefits", []):
                        st.write(f"- {benefit}")
                    
                    if asana.get("precautions"):
                        st.warning(f"**Precautions:** {asana.get('precautions')}")
                    
                    video_link = asana.get("video_link", "")
                    if video_link:
                        st.video(video_link)
        
        # Cooldown
        with st.expander("❄️ Cooldown"):
            st.write(sequence.get("cooldown", "No cooldown specified"))
        
        # Safety note
        st.info(f"⚠️ **Safety Note:** {sequence.get('safety_note', 'Practice safely and listen to your body.')}")
    
    with col2:
        # Practice timer (placeholder)
        st.markdown("### ⏱️ Practice Timer")
        st.info("Timer functionality coming soon!")
        
        # Start practice button
        if st.button("🕉️ Start Practice", use_container_width=True):
            st.success("Practice started! Breathe deeply...")
            
            # Log practice
            save_progress_log(st.session_state.user_id, {
                "yoga_completed": True
            })
else:
    st.info("👆 Set your preferences above to generate a personalized yoga sequence!")

# Yoga library
st.subheader("📚 Yoga Library")
st.markdown("Browse all available asanas by category and difficulty")

col1, col2 = st.columns(2)
with col1:
    category_filter = st.selectbox("Category", ["All", "Flexibility", "Strength", "Balance", "Restorative"])
with col2:
    difficulty_filter = st.selectbox("Difficulty", ["All", "Beginner", "Intermediate", "Advanced"])

if st.button("🔍 Browse Asanas"):
    st.info("Browse functionality coming soon!")

