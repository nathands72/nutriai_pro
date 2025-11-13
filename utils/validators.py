"""Validation utilities for user inputs"""
from typing import Dict, Optional

def validate_profile(data: Dict) -> tuple[bool, Optional[str]]:
    """
    Validate user profile data
    
    Returns:
        (is_valid, error_message)
    """
    # Required fields
    required_fields = ["name", "age", "gender", "height_cm", "weight_kg", 
                      "activity_level", "fitness_goal", "fitness_level"]
    
    for field in required_fields:
        if not data.get(field):
            return False, f"Missing required field: {field}"
    
    # Validate age
    age = data.get("age")
    if not isinstance(age, int) or age < 13 or age > 100:
        return False, "Age must be between 13 and 100"
    
    # Validate weight
    weight = data.get("weight_kg")
    if not isinstance(weight, (int, float)) or weight < 30 or weight > 300:
        return False, "Weight must be between 30 and 300 kg"
    
    # Validate height
    height = data.get("height_cm")
    if not isinstance(height, (int, float)) or height < 100 or height > 250:
        return False, "Height must be between 100 and 250 cm"
    
    # Validate gender
    if data.get("gender") not in ["Male", "Female", "Other"]:
        return False, "Gender must be Male, Female, or Other"
    
    return True, None

