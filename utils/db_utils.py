"""Database utility functions"""
import sqlite3
from typing import Dict, List, Any, Optional
from config import DATABASE_PATH
import json
from datetime import datetime


def get_db_connection():
    """Get database connection"""
    return sqlite3.connect(DATABASE_PATH)


def save_user_profile(user_data: Dict[str, Any]) -> int:
    """Save user profile to database"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO users (
            name, age, gender, height_cm, weight_kg,
            activity_level, fitness_goal, fitness_level,
            equipment, time_available, physical_limitations,
            dietary_restrictions, cuisine_preferences, cooking_skill,
            allergies, meditation_experience, yoga_experience
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_data.get("name"),
        user_data.get("age"),
        user_data.get("gender"),
        user_data.get("height_cm"),
        user_data.get("weight_kg"),
        user_data.get("activity_level"),
        user_data.get("fitness_goal"),
        user_data.get("fitness_level"),
        user_data.get("equipment"),
        user_data.get("time_available"),
        user_data.get("physical_limitations"),
        json.dumps(user_data.get("dietary_restrictions", [])),
        json.dumps(user_data.get("cuisine_preferences", [])),
        user_data.get("cooking_skill"),
        user_data.get("allergies"),
        user_data.get("meditation_experience"),
        user_data.get("yoga_experience")
    ))
    
    user_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return user_id


def get_user_profile(user_id: int = 1) -> Optional[Dict[str, Any]]:
    """Get user profile from database"""
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    conn.close()
    
    if row:
        profile = dict(row)
        # Parse JSON fields
        if profile.get("dietary_restrictions"):
            profile["dietary_restrictions"] = json.loads(profile["dietary_restrictions"])
        if profile.get("cuisine_preferences"):
            profile["cuisine_preferences"] = json.loads(profile["cuisine_preferences"])
        return profile
    return None


def save_daily_plan(user_id: int, plan_data: Dict[str, Any], date: str = None):
    """Save daily plan to database"""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    wellness_plan = plan_data.get("daily_wellness_plan", {})
    fitness = wellness_plan.get("fitness", {})
    nutrition = wellness_plan.get("nutrition", {})
    
    cursor.execute("""
        INSERT OR REPLACE INTO daily_plans (
            user_id, date, calorie_target, protein_target, carbs_target, fats_target,
            workout_plan, meal_plan, meditation_session, yoga_sequence
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        date,
        fitness.get("daily_calories"),
        fitness.get("macros", {}).get("protein_grams"),
        fitness.get("macros", {}).get("carbs_grams"),
        fitness.get("macros", {}).get("fats_grams"),
        json.dumps(fitness),
        json.dumps(nutrition),
        json.dumps(wellness_plan.get("meditation", {})),
        json.dumps(wellness_plan.get("yoga", {}))
    ))
    
    conn.commit()
    conn.close()


def save_progress_log(user_id: int, progress_data: Dict[str, Any], date: str = None):
    """Save progress log entry"""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        INSERT INTO progress_logs (
            user_id, date, weight_kg, calories_consumed,
            protein_consumed, carbs_consumed, fats_consumed,
            workout_completed, meditation_completed, yoga_completed,
            mood, stress_level, energy_level, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        date,
        progress_data.get("weight_kg"),
        progress_data.get("calories_consumed"),
        progress_data.get("protein_consumed"),
        progress_data.get("carbs_consumed"),
        progress_data.get("fats_consumed"),
        progress_data.get("workout_completed", False),
        progress_data.get("meditation_completed", False),
        progress_data.get("yoga_completed", False),
        progress_data.get("mood"),
        progress_data.get("stress_level"),
        progress_data.get("energy_level"),
        progress_data.get("notes")
    ))
    
    conn.commit()
    conn.close()


def get_progress_logs(user_id: int, limit: int = 30) -> List[Dict[str, Any]]:
    """Get progress logs for user"""
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM progress_logs
        WHERE user_id = ?
        ORDER BY date DESC
        LIMIT ?
    """, (user_id, limit))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]


def save_medical_report(user_id: int, report_data: Dict[str, Any], file_name: str):
    """Save medical report"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        INSERT INTO medical_reports (user_id, upload_date, report_data, file_name)
        VALUES (?, ?, ?, ?)
    """, (user_id, date, json.dumps(report_data), file_name))
    
    conn.commit()
    conn.close()


def get_medical_reports(user_id: int) -> List[Dict[str, Any]]:
    """Get medical reports for user"""
    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM medical_reports
        WHERE user_id = ?
        ORDER BY upload_date DESC
    """, (user_id,))
    
    rows = cursor.fetchall()
    conn.close()
    
    results = []
    for row in rows:
        report = dict(row)
        report["report_data"] = json.loads(report["report_data"])
        results.append(report)
    
    return results


def get_daily_plan(user_id: int, date: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """Fetch a user's daily wellness plan for a given date."""
    if date is None:
        date = datetime.now().strftime("%Y-%m-%d")

    conn = get_db_connection()
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM daily_plans
        WHERE user_id = ?
          AND date = ?
        LIMIT 1
    """, (user_id, date))

    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    plan = dict(row)
    json_fields = ("workout_plan", "meal_plan", "meditation_session", "yoga_sequence")
    for field in json_fields:
        value = plan.get(field)
        plan[field] = json.loads(value) if value else {}

    return plan
