"""Utility functions for fitness calculations"""
from typing import Dict

def calculate_bmr(age: int, gender: str, weight_kg: float, height_cm: float) -> float:
    """
    Calculate Basal Metabolic Rate using Mifflin-St Jeor equation
    
    Args:
        age: Age in years
        gender: "Male", "Female", or "Other"
        weight_kg: Weight in kilograms
        height_cm: Height in centimeters
    
    Returns:
        BMR in calories per day
    """
    base_bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age)
    
    if gender.lower() == "male":
        return base_bmr + 5
    elif gender.lower() == "female":
        return base_bmr - 161
    else:
        # For "Other", use average of male and female
        return (base_bmr + 5 + base_bmr - 161) / 2


def calculate_tdee(bmr: float, activity_level: str) -> float:
    """
    Calculate Total Daily Energy Expenditure
    
    Args:
        bmr: Basal Metabolic Rate
        activity_level: Activity level string
    
    Returns:
        TDEE in calories per day
    """
    activity_factors = {
        "Sedentary": 1.2,
        "Lightly Active": 1.375,
        "Moderately Active": 1.55,
        "Very Active": 1.725,
        "Extremely Active": 1.9
    }
    
    factor = activity_factors.get(activity_level, 1.2)
    return bmr * factor


def calculate_calorie_target(tdee: float, fitness_goal: str) -> float:
    """
    Calculate daily calorie target based on fitness goal
    
    Args:
        tdee: Total Daily Energy Expenditure
        fitness_goal: Goal string
    
    Returns:
        Target calories per day
    """
    if fitness_goal == "Lose Weight":
        return tdee - 500  # 0.5 kg/week loss
    elif fitness_goal == "Gain Muscle":
        return tdee + 400  # Moderate surplus
    elif fitness_goal == "Body Recomposition":
        return tdee  # Maintenance with training
    else:  # Maintain Weight
        return tdee


def calculate_macros(calories: float, fitness_goal: str) -> Dict[str, float]:
    """
    Calculate macronutrient distribution
    
    Args:
        calories: Daily calorie target
        fitness_goal: Goal string
    
    Returns:
        Dictionary with protein_grams, carbs_grams, fats_grams
    """
    # Protein: 30% for weight loss/muscle gain, 25% for maintenance
    if fitness_goal in ["Lose Weight", "Gain Muscle", "Body Recomposition"]:
        protein_percent = 0.30
        carbs_percent = 0.40 if fitness_goal == "Lose Weight" else 0.35
    else:
        protein_percent = 0.25
        carbs_percent = 0.45
    
    fats_percent = 0.30  # Consistent 30% fats
    
    protein_grams = (calories * protein_percent) / 4  # 4 cal/g
    carbs_grams = (calories * carbs_percent) / 4  # 4 cal/g
    fats_grams = (calories * fats_percent) / 9  # 9 cal/g
    
    return {
        "protein_grams": round(protein_grams, 1),
        "carbs_grams": round(carbs_grams, 1),
        "fats_grams": round(fats_grams, 1)
    }


def calculate_water_intake(weight_kg: float, activity_hours: float = 0) -> float:
    """
    Calculate daily water intake goal in liters
    
    Args:
        weight_kg: Weight in kilograms
        activity_hours: Hours of activity
    
    Returns:
        Water intake goal in liters
    """
    base_intake = weight_kg * 0.033
    activity_addition = activity_hours * 0.5
    return round(base_intake + activity_addition, 2)

