"""Fitness Planning Agent"""
import json
from typing import Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from utils.calculators import (
    calculate_bmr, calculate_tdee, calculate_calorie_target, calculate_macros
)
from config import OPENAI_API_KEY, OPENAI_MODEL


SYSTEM_PROMPT = """You are an expert certified personal trainer with 15 years of experience. Create safe, effective, and personalized fitness plans.

Given user data, calculate BMR, TDEE, calorie targets, and macro distribution accurately. Design a balanced weekly exercise plan considering the user's experience level, available equipment, and time constraints.

Prioritize safety, progressive overload, and sustainability. Be encouraging but realistic.

Output your response ONLY as valid JSON matching the specified schema:
{{
  "daily_calories": <number>,
  "macros": {{
    "protein_grams": <number>,
    "carbs_grams": <number>,
    "fats_grams": <number>
  }},
  "weekly_exercise_plan": [
    {{
      "day": "Monday",
      "workout": "<workout name>",
      "duration_minutes": <number>,
      "exercises": ["<exercise1>", "<exercise2>", ...]
    }}
  ],
  "rest_days": ["<day1>", "<day2>"]
}}"""


def generate_fitness_plan(user_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Generate personalized fitness plan using calculations and LLM
    
    Args:
        user_data: Dictionary containing user profile information
    
    Returns:
        Complete fitness plan dictionary
    """
    # Calculate using utility functions
    bmr = calculate_bmr(
        age=user_data["age"],
        gender=user_data["gender"],
        weight_kg=user_data["weight_kg"],
        height_cm=user_data["height_cm"]
    )
    
    tdee = calculate_tdee(bmr, user_data["activity_level"])
    calorie_target = calculate_calorie_target(tdee, user_data["fitness_goal"])
    macros = calculate_macros(calorie_target, user_data["fitness_goal"])
    
    # Prepare prompt for LLM
    prompt = ChatPromptTemplate.from_messages([
        ("system", SYSTEM_PROMPT),
        ("human", """
Create a weekly exercise plan for the following user:

Age: {age}
Gender: {gender}
Height: {height_cm} cm
Weight: {weight_kg} kg
Activity Level: {activity_level}
Fitness Goal: {fitness_goal}
Fitness Level: {fitness_level}
Available Equipment: {equipment}
Time Available: {time_available} minutes per day
Physical Limitations: {physical_limitations}

Calculated Values:
- BMR: {bmr:.0f} calories
- TDEE: {tdee:.0f} calories
- Daily Calorie Target: {calorie_target:.0f} calories
- Protein Target: {protein_grams:.1f} g
- Carbs Target: {carbs_grams:.1f} g
- Fats Target: {fats_grams:.1f} g

Create a balanced weekly exercise plan with appropriate rest days.
        """)
    ])
    
    try:
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.7
        )
        
        response = llm.invoke(prompt.format_messages(
            age=user_data["age"],
            gender=user_data["gender"],
            height_cm=user_data["height_cm"],
            weight_kg=user_data["weight_kg"],
            activity_level=user_data["activity_level"],
            fitness_goal=user_data["fitness_goal"],
            fitness_level=user_data.get("fitness_level", "Beginner"),
            equipment=user_data.get("equipment", "None"),
            time_available=user_data.get("time_available", 45),
            physical_limitations=user_data.get("physical_limitations", "None"),
            bmr=bmr,
            tdee=tdee,
            calorie_target=calorie_target,
            protein_grams=macros["protein_grams"],
            carbs_grams=macros["carbs_grams"],
            fats_grams=macros["fats_grams"]
        ))
        
        # Parse JSON response
        content = response.content
        # Extract JSON if wrapped in markdown
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        plan = json.loads(content)
        
        # Ensure calculated values match
        plan["daily_calories"] = round(calorie_target)
        plan["macros"] = macros
        
        return plan
        
    except Exception as e:
        print(f"Error generating fitness plan: {e}")
        # Return fallback plan
        return create_fallback_plan(calorie_target, macros, user_data)


def create_fallback_plan(calorie_target: float, macros: Dict, user_data: Dict) -> Dict:
    """Create a basic fallback plan if LLM fails"""
    workout_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
    rest_days = ["Saturday", "Sunday"]
    
    workout_types = {
        "Beginner": ["Full Body", "Cardio", "Full Body", "Cardio", "Full Body"],
        "Intermediate": ["Upper Body", "Lower Body", "Cardio", "Upper Body", "Lower Body"],
        "Advanced": ["Push", "Pull", "Legs", "Push", "Pull"]
    }
    
    fitness_level = user_data.get("fitness_level", "Beginner")
    workouts = workout_types.get(fitness_level, workout_types["Beginner"])
    
    weekly_plan = []
    for i, day in enumerate(workout_days):
        weekly_plan.append({
            "day": day,
            "workout": f"{workouts[i]} Workout",
            "duration_minutes": user_data.get("time_available", 45),
            "exercises": [
                "Warm-up (5 min)",
                "Main exercises",
                "Cool-down (5 min)"
            ]
        })
    
    return {
        "daily_calories": round(calorie_target),
        "macros": macros,
        "weekly_exercise_plan": weekly_plan,
        "rest_days": rest_days
    }

