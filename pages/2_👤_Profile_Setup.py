"""Profile Setup Page"""
import streamlit as st
from utils.db_utils import save_user_profile, get_user_profile
from utils.validators import validate_profile

st.set_page_config(page_title="Profile Setup", page_icon="👤", layout="wide")

st.title("👤 Profile Setup")
st.markdown("Complete your profile to get personalized wellness recommendations")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

# Check if profile exists
existing_profile = get_user_profile(st.session_state.user_id)

with st.form("profile_form"):
    st.subheader("Personal Information")
    
    col1, col2 = st.columns(2)
    with col1:
        name = st.text_input("Name *", value=existing_profile.get("name", "") if existing_profile else "")
        age = st.number_input("Age *", min_value=13, max_value=100, value=existing_profile.get("age", 30) if existing_profile else 30)
        gender = st.selectbox("Gender *", ["Male", "Female", "Other"], index=0 if not existing_profile else ["Male", "Female", "Other"].index(existing_profile.get("gender", "Male")))
    
    with col2:
        height_cm = st.number_input("Height (cm) *", min_value=100.0, max_value=250.0, value=float(existing_profile.get("height_cm", 170)) if existing_profile else 170.0)
        weight_kg = st.number_input("Weight (kg) *", min_value=30.0, max_value=300.0, value=float(existing_profile.get("weight_kg", 70)) if existing_profile else 70.0)
    
    st.subheader("Fitness Information")
    
    activity_level = st.radio(
        "Activity Level *",
        ["Sedentary", "Lightly Active", "Moderately Active", "Very Active", "Extremely Active"],
        index=0 if not existing_profile else ["Sedentary", "Lightly Active", "Moderately Active", "Very Active", "Extremely Active"].index(existing_profile.get("activity_level", "Sedentary")),
        help="Sedentary: Little to no exercise\nLightly Active: Light exercise 1-3 days/week\nModerately Active: Moderate exercise 3-5 days/week\nVery Active: Hard exercise 6-7 days/week\nExtremely Active: Very hard exercise & physical job"
    )
    
    fitness_goal = st.radio(
        "Fitness Goal *",
        ["Lose Weight", "Gain Muscle", "Maintain Weight", "Body Recomposition"],
        index=0 if not existing_profile else ["Lose Weight", "Gain Muscle", "Maintain Weight", "Body Recomposition"].index(existing_profile.get("fitness_goal", "Lose Weight"))
    )
    
    col1, col2 = st.columns(2)
    with col1:
        fitness_level = st.selectbox("Current Fitness Level *", ["Beginner", "Intermediate", "Advanced"], index=0 if not existing_profile else ["Beginner", "Intermediate", "Advanced"].index(existing_profile.get("fitness_level", "Beginner")))
        equipment = st.multiselect(
            "Available Equipment",
            ["Home", "Gym", "None"],
            default=existing_profile.get("equipment", "").split(", ") if existing_profile and existing_profile.get("equipment") else ["None"]
        )
    
    with col2:
        time_available = st.slider("Time Available per Day (minutes)", 0, 120, value=existing_profile.get("time_available", 45) if existing_profile else 45)
        physical_limitations = st.text_area("Physical Limitations (optional)", value=existing_profile.get("physical_limitations", "") if existing_profile else "")
    
    st.subheader("Dietary Preferences")
    
    col1, col2 = st.columns(2)
    with col1:
        dietary_restrictions = st.multiselect(
            "Dietary Restrictions",
            ["Vegetarian", "Vegan", "Gluten-Free", "Dairy-Free", "Nut-Free", "Low-Carb", "Keto"],
            default=existing_profile.get("dietary_restrictions", []) if existing_profile else []
        )
        cuisine_preferences = st.multiselect(
            "Cuisine Preferences",
            ["Indian", "Mediterranean", "Asian", "Mexican", "American", "Italian"],
            default=existing_profile.get("cuisine_preferences", []) if existing_profile else []
        )
    
    with col2:
        cooking_skill = st.selectbox("Cooking Skill Level", ["Beginner", "Intermediate", "Advanced"], index=0 if not existing_profile else ["Beginner", "Intermediate", "Advanced"].index(existing_profile.get("cooking_skill", "Beginner")))
        allergies = st.text_input("Allergies (comma-separated)", value=existing_profile.get("allergies", "") if existing_profile else "", help="e.g., peanuts, shellfish, dairy")
    
    st.subheader("Wellness Preferences")
    
    col1, col2 = st.columns(2)
    with col1:
        meditation_experience = st.selectbox("Meditation Experience", ["Beginner", "Intermediate", "Advanced"], index=0 if not existing_profile else ["Beginner", "Intermediate", "Advanced"].index(existing_profile.get("meditation_experience", "Beginner")))
    
    with col2:
        yoga_experience = st.selectbox("Yoga Experience", ["Beginner", "Intermediate", "Advanced"], index=0 if not existing_profile else ["Beginner", "Intermediate", "Advanced"].index(existing_profile.get("yoga_experience", "Beginner")))
    
    submitted = st.form_submit_button("Save Profile", use_container_width=True)
    
    if submitted:
        profile_data = {
            "name": name,
            "age": int(age),
            "gender": gender,
            "height_cm": float(height_cm),
            "weight_kg": float(weight_kg),
            "activity_level": activity_level,
            "fitness_goal": fitness_goal,
            "fitness_level": fitness_level,
            "equipment": ", ".join(equipment) if equipment else "None",
            "time_available": int(time_available),
            "physical_limitations": physical_limitations,
            "dietary_restrictions": dietary_restrictions,
            "cuisine_preferences": cuisine_preferences,
            "cooking_skill": cooking_skill,
            "allergies": allergies,
            "meditation_experience": meditation_experience,
            "yoga_experience": yoga_experience
        }
        
        is_valid, error_msg = validate_profile(profile_data)
        
        if is_valid:
            try:
                if existing_profile:
                    # Update existing profile
                    user_id = save_user_profile(profile_data)
                else:
                    user_id = save_user_profile(profile_data)
                
                st.success("✅ Profile saved successfully!")
                st.info("💡 Generate your wellness plan on the Fitness Plan page!")
            except Exception as e:
                st.error(f"Error saving profile: {e}")
        else:
            st.error(f"Validation error: {error_msg}")

