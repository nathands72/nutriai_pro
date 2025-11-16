"""Progress Dashboard Page"""
import streamlit as st
import pandas as pd
from utils.db_utils import get_user_profile, get_progress_logs, save_progress_log
from components.charts import create_weight_chart, create_activity_heatmap, create_workout_completion_chart
from datetime import datetime, timedelta

st.set_page_config(page_title="Progress", page_icon="📊", layout="wide")

st.title("📊 Progress Dashboard")
st.markdown("Track your wellness journey and celebrate your achievements")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    st.stop()

# Overview cards
st.subheader("📈 Overview")
logs = get_progress_logs(st.session_state.user_id, limit=100)

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    days_active = len(set(log.get("date") for log in logs if any([
        log.get("workout_completed"),
        log.get("meditation_completed"),
        log.get("yoga_completed")
    ])))
    st.metric("Days Active", days_active)

with col2:
    workouts = sum(1 for log in logs if log.get("workout_completed"))
    st.metric("Workouts Completed", workouts)

with col3:
    meals = sum(1 for log in logs if (log.get("calories_consumed") or 0) > 0)
    st.metric("Meals Logged", meals)

with col4:
    meditation_streak = 0
    for log in reversed(logs):
        if log.get("meditation_completed"):
            meditation_streak += 1
        else:
            break
    st.metric("Meditation Streak", f"{meditation_streak} days 🔥")

with col5:
    current_weight = user_profile.get("weight_kg") or 0
    if logs:
        starting_weight = logs[-1].get("weight_kg")
        if starting_weight is None:
            starting_weight = current_weight
    else:
        starting_weight = current_weight
    weight_change = current_weight - starting_weight
    st.metric("Current Weight", f"{current_weight:.1f} kg", f"{weight_change:+.1f} kg")

st.markdown("---")

# Weight progress
st.subheader("⚖️ Weight Progress")

# Log weight
with st.expander("➕ Log Weight"):
    new_weight = st.number_input("Weight (kg)", min_value=30.0, max_value=300.0, value=float(current_weight))
    if st.button("Save Weight"):
        save_progress_log(st.session_state.user_id, {"weight_kg": new_weight})
        st.success("Weight logged!")
        st.rerun()

# Weight chart
weight_data = []
for log in logs:
    if log.get("weight_kg"):
        weight_data.append({
            "date": log.get("date"),
            "weight_kg": log.get("weight_kg")
        })

if weight_data:
    fig = create_weight_chart(weight_data)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No weight data yet. Start logging your weight to see progress!")

st.markdown("---")

# Activity heatmap
st.subheader("🔥 Activity Heatmap")
if logs:
    activity_data = []
    for log in logs:
        activity_data.append({
            "date": log.get("date"),
            "workout_completed": log.get("workout_completed", False),
            "meditation_completed": log.get("meditation_completed", False),
            "yoga_completed": log.get("yoga_completed", False)
        })
    
    fig = create_activity_heatmap(activity_data)
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Start logging activities to see your heatmap!")

st.markdown("---")

# Weekly summary
st.subheader("📅 Weekly Summary")

# Calculate weekly stats
weekly_stats = {}
for log in logs:
    date = datetime.strptime(log.get("date", datetime.now().strftime("%Y-%m-%d")), "%Y-%m-%d")
    week_key = date.strftime("%Y-W%W")
    
    if week_key not in weekly_stats:
        weekly_stats[week_key] = {
            "week": week_key,
            "workouts": 0,
            "meditations": 0,
            "yoga_sessions": 0
        }
    
    if log.get("workout_completed"):
        weekly_stats[week_key]["workouts"] += 1
    if log.get("meditation_completed"):
        weekly_stats[week_key]["meditations"] += 1
    if log.get("yoga_completed"):
        weekly_stats[week_key]["yoga_sessions"] += 1

if weekly_stats:
    df = pd.DataFrame(list(weekly_stats.values()))
    df = df.tail(8)  # Last 8 weeks
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig = create_workout_completion_chart([{"week": w["week"], "completed": w["workouts"]} for w in df.to_dict("records")])
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.dataframe(df, use_container_width=True)
else:
    st.info("No weekly data yet. Keep tracking your activities!")

st.markdown("---")

# Achievements
st.subheader("🏆 Achievements")

achievements = []
if workouts >= 1:
    achievements.append("🎯 First Workout Completed")
if meditation_streak >= 7:
    achievements.append("🔥 7-Day Meditation Streak")
if workouts >= 50:
    achievements.append("💪 50 Workouts Milestone")
if weight_change < -5:
    achievements.append("📉 5kg Weight Loss")

if achievements:
    for achievement in achievements:
        st.success(achievement)
else:
    st.info("Complete activities to earn achievements!")

