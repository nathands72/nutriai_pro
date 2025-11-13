"""Nutrition & Recipe Agent"""
import json
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from utils.vector_db import get_vector_db
from config import OPENAI_API_KEY, OPENAI_MODEL

SYSTEM_PROMPT = """You are a registered dietitian specializing in healthy, practical meal planning. Recommend nutritious meals that match the user's macro targets while using their available ingredients.

Search the recipe database and select recipes that fit the calorie and macro targets within ±10%. Ensure nutritional balance, variety, and consider dietary restrictions.

Make healthy eating appealing and achievable. Provide clear instructions.

Output your response ONLY as valid JSON matching the specified schema:
{{
  "recommended_meals": [
    {{
      "meal_type": "Breakfast",
      "recipe_name": "<name>",
      "ingredients": ["<ingredient1>", "<ingredient2>", ...],
      "instructions": ["<step1>", "<step2>", ...],
      "prep_time_minutes": <number>,
      "cook_time_minutes": <number>,
      "servings": <number>,
      "nutrition": {{
        "calories": <number>,
        "protein_g": <number>,
        "carbs_g": <number>,
        "fats_g": <number>
      }}
    }}
  ],
  "daily_totals": {{
    "calories": <number>,
    "protein_g": <number>,
    "carbs_g": <number>,
    "fats_g": <number>
  }},
  "missing_ingredients": ["<ingredient1>", ...],
  "shopping_list": ["<ingredient1>", ...]
}}"""


def generate_meal_plan(
    available_ingredients: List[str],
    calorie_target: float,
    macro_targets: Dict[str, float],
    dietary_restrictions: List[str],
    cuisine_preferences: List[str],
    cooking_skill: str,
    time_available: int,
    num_meals: int = 3
) -> Dict[str, Any]:
    """
    Generate meal plan using vector search and LLM
    
    Args:
        available_ingredients: List of available ingredients
        calorie_target: Daily calorie target
        macro_targets: Dictionary with protein_grams, carbs_grams, fats_grams
        dietary_restrictions: List of dietary restrictions
        cuisine_preferences: List of preferred cuisines
        cooking_skill: Skill level (Beginner, Intermediate, Advanced)
        time_available: Minutes available for cooking
        num_meals: Number of meals per day
    
    Returns:
        Complete meal plan dictionary
    """
    # Search recipes using vector database
    vector_db = get_vector_db()
    
    # Create search query from ingredients
    query = ", ".join(available_ingredients[:10])  # Limit for query
    
    # Search for recipes
    max_calories_per_meal = (calorie_target / num_meals) * 1.1  # 10% tolerance
    min_protein_per_meal = (macro_targets["protein_grams"] / num_meals) * 0.9
    
    search_results = vector_db.search(
        query=query,
        k=20,
        dietary_restrictions=dietary_restrictions if dietary_restrictions else None,
        max_calories=int(max_calories_per_meal),
        min_protein=int(min_protein_per_meal)
    )
    
    # Prepare prompt for LLM
    recipes_text = ""
    for i, recipe in enumerate(search_results[:15], 1):
        recipes_text += f"""
Recipe {i}:
- Name: {recipe['name']}
- Calories: {recipe['nutrition']['calories']} per serving
- Protein: {recipe['nutrition']['protein_g']}g, Carbs: {recipe['nutrition']['carbs_g']}g, Fats: {recipe['nutrition']['fats_g']}g
- Prep: {recipe['prep_time_minutes']} min, Cook: {recipe['cook_time_minutes']} min
- Ingredients: {', '.join(recipe['ingredients'][:5])}
- Dietary Tags: {', '.join(recipe.get('dietary_tags', []))}
- Cuisine: {recipe.get('cuisine', 'Various')}
- Difficulty: {recipe.get('difficulty', 'Beginner')}
"""
    
    try:
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.7
        )
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", """
Create a {num_meals}-meal plan for the following:

Available Ingredients: {ingredients}
Daily Calorie Target: {calories:.0f} calories
Macro Targets:
  - Protein: {protein:.1f}g
  - Carbs: {carbs:.1f}g
  - Fats: {fats:.1f}g
Dietary Restrictions: {restrictions}
Cuisine Preferences: {cuisines}
Cooking Skill: {skill}
Time Available: {time} minutes

Available Recipes from Database:
{recipes}

Select {num_meals} recipes that:
1. Use available ingredients where possible
2. Match calorie targets (within ±10%)
3. Meet macro targets across all meals
4. Fit dietary restrictions
5. Match cuisine preferences if possible
6. Are appropriate for cooking skill level

Create a complete meal plan with full recipe details.
            """)
        ])
        
        response = llm.invoke(prompt.format_messages(
            num_meals=num_meals,
            ingredients=", ".join(available_ingredients),
            calories=calorie_target,
            protein=macro_targets["protein_grams"],
            carbs=macro_targets["carbs_grams"],
            fats=macro_targets["fats_grams"],
            restrictions=", ".join(dietary_restrictions) if dietary_restrictions else "None",
            cuisines=", ".join(cuisine_preferences) if cuisine_preferences else "Any",
            skill=cooking_skill,
            time=time_available,
            recipes=recipes_text
        ))
        
        content = response.content
        # Extract JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        meal_plan = json.loads(content)
        
        # If LLM didn't use full recipe data, enrich with actual recipe details
        if search_results and "recommended_meals" in meal_plan:
            for meal in meal_plan["recommended_meals"]:
                # Find matching recipe in search results
                for recipe in search_results:
                    if recipe["name"].lower() in meal["recipe_name"].lower():
                        # Enrich with full recipe details
                        meal["ingredients"] = recipe.get("ingredients", meal.get("ingredients", []))
                        meal["instructions"] = recipe.get("instructions", meal.get("instructions", []))
                        meal["prep_time_minutes"] = recipe.get("prep_time_minutes", meal.get("prep_time_minutes", 10))
                        meal["cook_time_minutes"] = recipe.get("cook_time_minutes", meal.get("cook_time_minutes", 15))
                        meal["servings"] = recipe.get("servings", meal.get("servings", 1))
                        meal["nutrition"] = recipe.get("nutrition", meal.get("nutrition", {}))
                        break
        
        return meal_plan
        
    except Exception as e:
        print(f"Error generating meal plan: {e}")
        return create_fallback_meal_plan(
            search_results[:num_meals] if search_results else [],
            calorie_target,
            macro_targets,
            num_meals
        )


def create_fallback_meal_plan(
    recipes: List[Dict],
    calorie_target: float,
    macro_targets: Dict,
    num_meals: int
) -> Dict:
    """Create fallback meal plan from recipe results"""
    meal_types = ["Breakfast", "Lunch", "Dinner", "Snack", "Snack"]
    
    recommended_meals = []
    total_calories = 0
    total_protein = 0
    total_carbs = 0
    total_fats = 0
    
    for i in range(min(num_meals, len(recipes))):
        recipe = recipes[i]
        meal = {
            "meal_type": meal_types[i] if i < len(meal_types) else "Meal",
            "recipe_name": recipe.get("name", "Recipe"),
            "ingredients": recipe.get("ingredients", []),
            "instructions": recipe.get("instructions", []),
            "prep_time_minutes": recipe.get("prep_time_minutes", 10),
            "cook_time_minutes": recipe.get("cook_time_minutes", 15),
            "servings": recipe.get("servings", 1),
            "nutrition": recipe.get("nutrition", {})
        }
        recommended_meals.append(meal)
        
        nutrition = meal["nutrition"]
        total_calories += nutrition.get("calories", 0)
        total_protein += nutrition.get("protein_g", 0)
        total_carbs += nutrition.get("carbs_g", 0)
        total_fats += nutrition.get("fats_g", 0)
    
    return {
        "recommended_meals": recommended_meals,
        "daily_totals": {
            "calories": round(total_calories),
            "protein_g": round(total_protein, 1),
            "carbs_g": round(total_carbs, 1),
            "fats_g": round(total_fats, 1)
        },
        "missing_ingredients": [],
        "shopping_list": []
    }

