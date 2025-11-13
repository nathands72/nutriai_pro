"""Fitness Plan Page"""
import streamlit as st
import plotly.graph_objects as go
import sqlite3
from utils.db_utils import get_user_profile, save_daily_plan, get_db_connection
from utils.calculators import calculate_bmr, calculate_tdee, calculate_calorie_target, calculate_macros
from agents.fitness_agent import generate_fitness_plan
from workflows.wellness_graph import run_wellness_workflow
from datetime import datetime

st.set_page_config(page_title="Fitness Plan", page_icon="💪", layout="wide")

st.title("💪 Fitness Plan")
st.markdown("Your personalized fitness and nutrition targets")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    if st.button("Go to Profile Setup"):
        st.switch_page("pages/2_👤_Profile_Setup.py")
    st.stop()

# Calculate and display metrics
st.subheader("📊 Daily Calorie & Macro Summary")

bmr = calculate_bmr(
    user_profile["age"],
    user_profile["gender"],
    user_profile["weight_kg"],
    user_profile["height_cm"]
)
tdee = calculate_tdee(bmr, user_profile["activity_level"])
calorie_target = calculate_calorie_target(tdee, user_profile["fitness_goal"])
macros = calculate_macros(calorie_target, user_profile["fitness_goal"])

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Daily Calories", f"{calorie_target:.0f}")
with col2:
    st.metric("Protein", f"{macros['protein_grams']:.1f}g")
with col3:
    st.metric("Carbs", f"{macros['carbs_grams']:.1f}g")
with col4:
    st.metric("Fats", f"{macros['fats_grams']:.1f}g")

# Macro pie chart
st.subheader("📈 Macro Distribution")
fig = go.Figure(data=[go.Pie(
    labels=['Protein', 'Carbs', 'Fats'],
    values=[
        (macros['protein_grams'] * 4) / calorie_target * 100,
        (macros['carbs_grams'] * 4) / calorie_target * 100,
        (macros['fats_grams'] * 9) / calorie_target * 100
    ],
    hole=0.4,
    marker_colors=['#FF6B6B', '#4ECDC4', '#FFE66D']
)])
fig.update_layout(height=300)
st.plotly_chart(fig, use_container_width=True)

# Generate workout plan
if st.button("🔄 Generate/Refresh Workout Plan", use_container_width=True):
    with st.spinner("Generating your personalized workout plan..."):
        try:
            fitness_plan = generate_fitness_plan(user_profile)
            
            # Save to session state
            st.session_state.fitness_plan = fitness_plan
            
            st.success("✅ Workout plan generated!")
        except Exception as e:
            st.error(f"Error generating plan: {e}")

# Display workout plan
if "fitness_plan" in st.session_state:
    fitness_plan = st.session_state.fitness_plan
else:
    # Try to load from database
    today_date = datetime.now().strftime("%Y-%m-%d")
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT workout_plan FROM daily_plans WHERE user_id = ? AND date = ?", (st.session_state.user_id, today_date))
    plan_row = cursor.fetchone()
    conn.close()
    
    if plan_row and plan_row["workout_plan"]:
        import json
        fitness_plan = json.loads(plan_row["workout_plan"])
        st.session_state.fitness_plan = fitness_plan
    else:
        fitness_plan = None

if fitness_plan:
    st.subheader("📅 Weekly Exercise Plan")
    
    weekly_plan = fitness_plan.get("weekly_exercise_plan", [])
    
    # Today's workout
    today_name = datetime.now().strftime("%A")
    today_workout = next((w for w in weekly_plan if w.get("day") == today_name), None)
    
    if today_workout:
        st.markdown(f"### Today's Workout: {today_workout.get('workout', 'N/A')}")
        st.write(f"**Duration:** {today_workout.get('duration_minutes', 0)} minutes")
        st.write("**Exercises:**")
        for exercise in today_workout.get("exercises", []):
            st.write(f"- {exercise}")
        
        if st.button("✓ Mark as Complete", use_container_width=True):
            from utils.db_utils import save_progress_log
            save_progress_log(st.session_state.user_id, {"workout_completed": True})
            st.success("Workout marked as complete!")
    
    # Weekly calendar
    st.markdown("### 📆 This Week")
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    rest_days = fitness_plan.get("rest_days", [])
    
    cols = st.columns(7)
    for i, day in enumerate(days):
        with cols[i]:
            workout = next((w for w in weekly_plan if w.get("day") == day), None)
            if day in rest_days:
                st.markdown(f"**{day[:3]}**\n\n🔵 Rest Day")
            elif workout:
                st.markdown(f"**{day[:3]}**\n\n💪 {workout.get('workout', 'Workout')[:15]}...\n{workout.get('duration_minutes', 0)} min")
            else:
                st.markdown(f"**{day[:3]}**\n\n—")
            
            if day == today_name:
                st.markdown("⬅️ **Today**")

