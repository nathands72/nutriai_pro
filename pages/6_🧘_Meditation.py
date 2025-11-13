"""Meditation Hub Page"""
import streamlit as st
from utils.db_utils import get_user_profile, get_progress_logs, save_progress_log
from agents.meditation_agent import recommend_meditation
from datetime import datetime

st.set_page_config(page_title="Meditation", page_icon="🧘", layout="wide")

st.title("🧘 Meditation Hub")
st.markdown("Personalized meditation and mindfulness sessions")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    st.stop()

# Mood check-in
st.subheader("😊 Mood Check-In")

col1, col2 = st.columns(2)
with col1:
    mood = st.selectbox(
        "How are you feeling?",
        ["Calm", "Stressed", "Anxious", "Energetic", "Tired", "Irritable", "Sad"]
    )
    stress_level = st.slider("Stress Level (1-10)", 1, 10, 5)

with col2:
    available_time = st.selectbox("Available Time", [5, 10, 15, 20, 30], index=1)
    specific_concerns = st.multiselect(
        "Specific Concerns",
        ["Sleep", "Focus", "Anxiety", "Anger Management"]
    )

if st.button("🔍 Get Recommendation", use_container_width=True):
    # Calculate meditation streak
    logs = get_progress_logs(st.session_state.user_id, limit=30)
    streak = 0
    for log in reversed(logs):
        if log.get("meditation_completed"):
            streak += 1
        else:
            break
    
    with st.spinner("Finding the perfect meditation for you..."):
        try:
            recommendation = recommend_meditation(
                mood=mood,
                stress_level=stress_level,
                available_time=available_time,
                experience_level=user_profile.get("meditation_experience", "Beginner"),
                specific_concerns=specific_concerns if specific_concerns else None,
                meditation_streak=streak
            )
            
            st.session_state.meditation_recommendation = recommendation
            st.success("✅ Meditation session recommended!")
        except Exception as e:
            st.error(f"Error generating recommendation: {e}")

# Display recommendation
if "meditation_recommendation" in st.session_state:
    rec = st.session_state.meditation_recommendation
    
    meditation = rec.get("recommended_meditation", {})
    
    st.subheader("🎯 Today's Meditation")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown(f"### {meditation.get('name', 'Meditation Session')}")
        st.write(f"**Duration:** {meditation.get('duration_minutes', 0)} minutes")
        st.write(f"**Category:** {meditation.get('category', 'N/A')}")
        
        st.write("**Benefits:**")
        for benefit in meditation.get("benefits", []):
            st.write(f"- {benefit}")
        
        # Script preview
        with st.expander("📜 View Script"):
            st.write(meditation.get("script_preview", "No script available."))
        
        # Audio link (placeholder)
        audio_link = meditation.get("audio_link", "")
        if audio_link:
            st.audio(audio_link, format='audio/mp3')
    
    with col2:
        # Breathing exercise
        breathing = rec.get("breathing_exercise", {})
        st.markdown("### 🫁 Breathing Exercise")
        st.write(f"**{breathing.get('name', 'Breathing')}**")
        st.write(breathing.get("instructions", ""))
        st.write(f"**Repetitions:** {breathing.get('repetitions', 0)}")
        st.write(f"**Duration:** {breathing.get('duration_minutes', 0)} minutes")
        
        # Mindfulness tip
        st.markdown("### 💡 Mindfulness Tip")
        st.info(rec.get("mindfulness_tip", ""))
    
    # Start meditation button
    if st.button("🧘 Start Meditation", use_container_width=True):
        st.success("Meditation started! Focus on your breath...")
        
        # Log meditation
        save_progress_log(st.session_state.user_id, {
            "meditation_completed": True,
            "mood": mood,
            "stress_level": stress_level
        })
    
    # Meditation streak
    st.subheader("🔥 Meditation Streak")
    streak = rec.get("meditation_streak", 0)
    st.metric("Current Streak", f"{streak} days 🔥")
    
    if streak > 0:
        st.success(f"Keep it up! You've meditated {streak} days in a row!")
else:
    st.info("👆 Complete the mood check-in above to get a personalized meditation recommendation!")

# Meditation library
st.subheader("📚 Meditation Library")
st.markdown("Browse all available meditations by category, duration, and experience level")

col1, col2, col3 = st.columns(3)
with col1:
    category_filter = st.selectbox("Category", ["All", "Stress Relief", "Sleep", "Focus", "Anxiety", "Breath Awareness"])
with col2:
    duration_filter = st.selectbox("Duration", ["All", "5", "10", "15", "20", "30"])
with col3:
    level_filter = st.selectbox("Experience Level", ["All", "Beginner", "Intermediate", "Advanced"])

if st.button("🔍 Browse Meditations"):
    st.info("Browse functionality coming soon!")

