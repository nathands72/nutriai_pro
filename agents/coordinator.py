"""Wellness Coordinator Agent - Orchestrates all agents"""
import json
from datetime import datetime
from typing import Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENAI_API_KEY, OPENAI_MODEL

SYSTEM_PROMPT = """You are the Wellness Coordinator for NutriAI Pro+. Synthesize outputs from all wellness agents into a unified daily wellness plan.

Combine fitness, nutrition, medical insights, meditation, and yoga recommendations into a cohesive, personalized plan. Generate motivational messages and set daily wellness focus.

Provide encouraging, supportive language that inspires users to achieve their wellness goals.

Output your response ONLY as valid JSON matching the specified schema:
{{
  "user_name": "<name>",
  "date": "<YYYY-MM-DD>",
  "daily_wellness_plan": {{
    "fitness": {{ /* fitness plan */ }},
    "nutrition": {{ /* meal plan */ }},
    "medical": {{ /* medical insights */ }},
    "meditation": {{ /* meditation recommendation */ }},
    "yoga": {{ /* yoga sequence */ }}
  }},
  "motivational_quote": "<quote>",
  "daily_focus": "<focus text>",
  "wellness_score": <number 0-100>,
  "reminders": {{
    "hydration_goal_liters": <number>,
    "sleep_window": "<time>",
    "supplement_suggestion": "<suggestion>"
  }}
}}"""


def synthesize_wellness_plan(
    user_name: str,
    fitness_plan: Dict[str, Any],
    meal_plan: Dict[str, Any],
    medical_insights: Dict[str, Any] = None,
    meditation_recommendation: Dict[str, Any] = None,
    yoga_sequence: Dict[str, Any] = None
) -> Dict[str, Any]:
    """
    Synthesize all agent outputs into unified wellness plan
    
    Args:
        user_name: User's name
        fitness_plan: Output from Fitness Agent
        meal_plan: Output from Nutrition Agent
        medical_insights: Optional output from Medical Agent
        meditation_recommendation: Optional output from Meditation Agent
        yoga_sequence: Optional output from Yoga Agent
    
    Returns:
        Complete wellness plan dictionary
    """
    try:
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.8
        )
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", """
Synthesize a unified daily wellness plan for {name}:

Fitness Plan:
{fitness}

Nutrition Plan:
{nutrition}

Medical Insights:
{medical}

Meditation Recommendation:
{meditation}

Yoga Sequence:
{yoga}

Create a cohesive plan with:
1. Motivational quote
2. Daily focus area
3. Wellness score (0-100)
4. Reminders for hydration, sleep, supplements

Date: {date}
            """)
        ])
        
        response = llm.invoke(prompt.format_messages(
            name=user_name,
            fitness=json.dumps(fitness_plan, indent=2),
            nutrition=json.dumps(meal_plan, indent=2),
            medical=json.dumps(medical_insights, indent=2) if medical_insights else "None",
            meditation=json.dumps(meditation_recommendation, indent=2) if meditation_recommendation else "None",
            yoga=json.dumps(yoga_sequence, indent=2) if yoga_sequence else "None",
            date=datetime.now().strftime("%Y-%m-%d")
        ))
        
        content = response.content
        # Extract JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        plan = json.loads(content)
        
        # Ensure all components are included
        plan["daily_wellness_plan"] = {
            "fitness": fitness_plan,
            "nutrition": meal_plan,
            "medical": medical_insights or {},
            "meditation": meditation_recommendation or {},
            "yoga": yoga_sequence or {}
        }
        
        return plan
        
    except Exception as e:
        print(f"Error synthesizing wellness plan: {e}")
        # Return fallback plan
        return create_fallback_plan(
            user_name,
            fitness_plan,
            meal_plan,
            medical_insights,
            meditation_recommendation,
            yoga_sequence
        )


def create_fallback_plan(
    user_name: str,
    fitness_plan: Dict,
    meal_plan: Dict,
    medical_insights: Dict = None,
    meditation_recommendation: Dict = None,
    yoga_sequence: Dict = None
) -> Dict:
    """Create fallback wellness plan"""
    motivational_quotes = [
        "Progress is not about perfection. Every healthy choice you make today is an investment in tomorrow's you.",
        "Small steps forward are still progress. Celebrate each healthy decision you make.",
        "Your wellness journey is unique. Trust the process and be kind to yourself.",
        "Today is a new opportunity to nourish your body and mind. You've got this!",
        "Consistency beats perfection. Show up for yourself today, no matter how small the step."
    ]
    
    import random
    quote = random.choice(motivational_quotes)
    
    # Calculate wellness score (simple heuristic)
    score = 70  # Base score
    if fitness_plan.get("weekly_exercise_plan"):
        score += 10
    if meal_plan.get("recommended_meals"):
        score += 10
    if meditation_recommendation:
        score += 5
    if yoga_sequence:
        score += 5
    
    # Determine daily focus
    focus_areas = [
        "Stress management through mindful eating and movement",
        "Building strength and flexibility",
        "Nourishing your body with whole foods",
        "Finding balance in your wellness routine",
        "Prioritizing recovery and rest"
    ]
    focus = random.choice(focus_areas)
    
    return {
        "user_name": user_name,
        "date": datetime.now().strftime("%Y-%m-%d"),
        "daily_wellness_plan": {
            "fitness": fitness_plan,
            "nutrition": meal_plan,
            "medical": medical_insights or {},
            "meditation": meditation_recommendation or {},
            "yoga": yoga_sequence or {}
        },
        "motivational_quote": quote,
        "daily_focus": focus,
        "wellness_score": min(score, 100),
        "reminders": {
            "hydration_goal_liters": 2.5,
            "sleep_window": "10:30 PM - 6:30 AM (8 hours)",
            "supplement_suggestion": "Consider Omega-3 (consult doctor)"
        }
    }

