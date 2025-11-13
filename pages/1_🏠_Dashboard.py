"""Dashboard - Main landing page"""
import streamlit as st
from datetime import datetime
from utils.db_utils import get_user_profile, get_progress_logs, get_daily_plan
from components.cards import info_card, metric_card

st.set_page_config(page_title="Dashboard", page_icon="🏠", layout="wide")

st.title("🏠 Dashboard")
st.markdown("---")

# Get user profile
if "user_id" not in st.session_state:
    st.session_state.user_id = 1  # Default to user 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    if st.button("Go to Profile Setup"):
        st.switch_page("pages/2_👤_Profile_Setup.py")
    st.stop()

# Welcome message
user_name = user_profile.get("name", "User")
today = datetime.now().strftime("%B %d, %Y")
st.subheader(f"Welcome back, {user_name}! 👋")
st.caption(f"Today is {today}")

# Get today's plan
today_date = datetime.now().strftime("%Y-%m-%d")
daily_plan = get_daily_plan(st.session_state.user_id, today_date)

# Quick stats
col1, col2, col3, col4 = st.columns(4)

with col1:
    if daily_plan:
        plan_data = daily_plan.get("workout_plan", {})
        calories = plan_data.get("daily_calories", 0)
        metric_card("Daily Calories", f"{calories:.0f}", help_text="Target calories for today")
    else:
        metric_card("Daily Calories", "—", help_text="Complete profile to get your plan")

with col2:
    # Get workout status
    logs = get_progress_logs(st.session_state.user_id, limit=1)
    workout_completed = logs[0].get("workout_completed", False) if logs else False
    status = "✓ Completed" if workout_completed else "Pending"
    metric_card("Today's Workout", status)

with col3:
    # Meditation streak
    logs = get_progress_logs(st.session_state.user_id, limit=30)
    streak = 0
    for log in reversed(logs):
        if log.get("meditation_completed"):
            streak += 1
        else:
            break
    metric_card("Meditation Streak", f"{streak} days 🔥")

with col4:
    current_weight = user_profile.get("weight_kg", 0)
    metric_card("Current Weight", f"{current_weight:.1f} kg")

st.markdown("---")

# Today's plan summary
st.subheader("📅 Today's Wellness Plan")

if daily_plan:
    plan_data = daily_plan.get("workout_plan", {})
    nutrition_data = daily_plan.get("meal_plan", {})
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 💪 Fitness")
        if plan_data:
            st.write(f"**Calories:** {plan_data.get('daily_calories', 0):.0f}")
            macros = plan_data.get("macros", {})
            st.write(f"**Protein:** {macros.get('protein_grams', 0):.1f}g")
            st.write(f"**Carbs:** {macros.get('carbs_grams', 0):.1f}g")
            st.write(f"**Fats:** {macros.get('fats_grams', 0):.1f}g")
        
        st.markdown("### 🍽️ Nutrition")
        if nutrition_data:
            meals = nutrition_data.get("recommended_meals", [])
            st.write(f"**Meals planned:** {len(meals)}")
    
    with col2:
        st.markdown("### 🧘 Meditation")
        if daily_plan.get("meditation_session"):
            med_data = daily_plan.get("meditation_session", {})
            st.write(f"**Session:** {med_data.get('recommended_meditation', {}).get('name', 'N/A')}")
        
        st.markdown("### 🕉️ Yoga")
        if daily_plan.get("yoga_sequence"):
            yoga_data = daily_plan.get("yoga_sequence", {})
            st.write(f"**Sequence:** {yoga_data.get('sequence_name', 'N/A')}")
else:
    info_card("No Plan Yet", "Generate your personalized wellness plan to get started!")

st.markdown("---")

# Quick actions
st.subheader("⚡ Quick Actions")
col1, col2, col3, col4 = st.columns(4)

with col1:
    if st.button("🍽️ Log Meal", use_container_width=True):
        st.switch_page("pages/4_🍽️_Nutrition_Hub.py")

with col2:
    if st.button("💪 Start Workout", use_container_width=True):
        st.switch_page("pages/3_💪_Fitness_Plan.py")

with col3:
    if st.button("🧘 Begin Meditation", use_container_width=True):
        st.switch_page("pages/6_🧘_Meditation.py")

with col4:
    if st.button("🕉️ Yoga Practice", use_container_width=True):
        st.switch_page("pages/7_🕉️_Yoga_Studio.py")

st.markdown("---")

# Recent activity
st.subheader("📊 Recent Activity")
logs = get_progress_logs(st.session_state.user_id, limit=5)

if logs:
    for log in logs:
        date = log.get("date", "")
        activities = []
        if log.get("workout_completed"):
            activities.append("💪 Workout")
        if log.get("meditation_completed"):
            activities.append("🧘 Meditation")
        if log.get("yoga_completed"):
            activities.append("🕉️ Yoga")
        
        if activities:
            st.write(f"**{date}:** {', '.join(activities)}")
else:
    st.info("No recent activity. Start tracking your wellness journey today!")

