"""Nutrition Hub Page"""
import streamlit as st
from utils.db_utils import get_user_profile
from agents.nutrition_agent import generate_meal_plan
from datetime import datetime

st.set_page_config(page_title="Nutrition Hub", page_icon="🍽️", layout="wide")

st.title("🍽️ Nutrition Hub")
st.markdown("Personalized meal plans and recipe recommendations")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    st.stop()

# Get calorie and macro targets from fitness plan
from utils.calculators import calculate_bmr, calculate_tdee, calculate_calorie_target, calculate_macros

bmr = calculate_bmr(
    user_profile["age"],
    user_profile["gender"],
    user_profile["weight_kg"],
    user_profile["height_cm"]
)
tdee = calculate_tdee(bmr, user_profile["activity_level"])
calorie_target = calculate_calorie_target(tdee, user_profile["fitness_goal"])
macros = calculate_macros(calorie_target, user_profile["fitness_goal"])

# Ingredient input
st.subheader("📝 Available Ingredients")
ingredients_text = st.text_area(
    "Enter ingredients (comma-separated)",
    placeholder="e.g., chicken, rice, broccoli, olive oil, eggs",
    help="List ingredients you have available"
)

col1, col2 = st.columns(2)
with col1:
    num_meals = st.number_input("Number of meals", min_value=1, max_value=5, value=3)
    cooking_time = st.slider("Time available for cooking (minutes)", 10, 120, 30)

with col2:
    dietary_restrictions = st.multiselect(
        "Dietary Restrictions",
        ["Vegetarian", "Vegan", "Gluten-Free", "Dairy-Free", "Nut-Free", "Low-Carb", "Keto"],
        default=user_profile.get("dietary_restrictions", [])
    )

if st.button("🔍 Search Recipes", use_container_width=True):
    if ingredients_text:
        ingredients_list = [ing.strip() for ing in ingredients_text.split(",")]
        
        with st.spinner("Generating meal plan..."):
            try:
                meal_plan = generate_meal_plan(
                    available_ingredients=ingredients_list,
                    calorie_target=calorie_target,
                    macro_targets=macros,
                    dietary_restrictions=dietary_restrictions,
                    cuisine_preferences=user_profile.get("cuisine_preferences", []),
                    cooking_skill=user_profile.get("cooking_skill", "Beginner"),
                    time_available=cooking_time,
                    num_meals=num_meals
                )
                
                st.session_state.meal_plan = meal_plan
                st.success("✅ Meal plan generated!")
            except Exception as e:
                st.error(f"Error generating meal plan: {e}")
    else:
        st.warning("Please enter some ingredients!")

# Display meal plan
if "meal_plan" in st.session_state:
    meal_plan = st.session_state.meal_plan
    
    st.subheader("🍽️ Today's Meal Plan")
    
    meals = meal_plan.get("recommended_meals", [])
    
    for i, meal in enumerate(meals):
        with st.expander(f"🍴 {meal.get('meal_type', 'Meal')}: {meal.get('recipe_name', 'Recipe')}", expanded=i==0):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.write("**Ingredients:**")
                for ingredient in meal.get("ingredients", []):
                    st.write(f"- {ingredient}")
                
                st.write("**Instructions:**")
                for j, instruction in enumerate(meal.get("instructions", []), 1):
                    st.write(f"{j}. {instruction}")
            
            with col2:
                st.write("**Nutrition (per serving):**")
                nutrition = meal.get("nutrition", {})
                st.metric("Calories", f"{nutrition.get('calories', 0)}")
                st.metric("Protein", f"{nutrition.get('protein_g', 0):.1f}g")
                st.metric("Carbs", f"{nutrition.get('carbs_g', 0):.1f}g")
                st.metric("Fats", f"{nutrition.get('fats_g', 0):.1f}g")
                
                st.write(f"**Prep:** {meal.get('prep_time_minutes', 0)} min")
                st.write(f"**Cook:** {meal.get('cook_time_minutes', 0)} min")
                st.write(f"**Servings:** {meal.get('servings', 1)}")
                
                if st.button(f"✓ Log as Eaten", key=f"log_{i}"):
                    st.success("Meal logged!")
    
    # Daily totals
    st.subheader("📊 Daily Nutrition Summary")
    daily_totals = meal_plan.get("daily_totals", {})
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        calories = daily_totals.get("calories", 0)
        progress = min(calories / calorie_target * 100, 100)
        st.metric("Calories", f"{calories:.0f} / {calorie_target:.0f}", f"{progress:.1f}%")
        st.progress(progress / 100)
    
    with col2:
        protein = daily_totals.get("protein_g", 0)
        progress = min(protein / macros["protein_grams"] * 100, 100)
        st.metric("Protein", f"{protein:.1f}g / {macros['protein_grams']:.1f}g", f"{progress:.1f}%")
        st.progress(progress / 100)
    
    with col3:
        carbs = daily_totals.get("carbs_g", 0)
        progress = min(carbs / macros["carbs_grams"] * 100, 100)
        st.metric("Carbs", f"{carbs:.1f}g / {macros['carbs_grams']:.1f}g", f"{progress:.1f}%")
        st.progress(progress / 100)
    
    with col4:
        fats = daily_totals.get("fats_g", 0)
        progress = min(fats / macros["fats_grams"] * 100, 100)
        st.metric("Fats", f"{fats:.1f}g / {macros['fats_grams']:.1f}g", f"{progress:.1f}%")
        st.progress(progress / 100)
    
    # Shopping list
    if meal_plan.get("shopping_list"):
        st.subheader("🛒 Shopping List")
        for item in meal_plan["shopping_list"]:
            st.write(f"- {item}")

