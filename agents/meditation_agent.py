"""Meditation & Mindfulness Agent"""
import json
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENAI_API_KEY, OPENAI_MODEL, MEDITATIONS_FILE

SYSTEM_PROMPT = """You are a certified mindfulness coach with expertise in meditation and stress management.

Given the user's mood and stress level, recommend an appropriate meditation session from the database. Consider their available time and experience level.

Provide supportive, calming language. Include practical breathing exercises and daily mindfulness tips.

Focus on stress relief for high stress levels (7-10), sleep preparation for tired mood, anxiety management for anxious mood, and focus enhancement for energetic mood.

Output your response ONLY as valid JSON matching the specified schema:
{{
  "recommended_meditation": {{
    "name": "<name>",
    "duration_minutes": <number>,
    "category": "<category>",
    "audio_link": "<url>",
    "script_preview": "<preview text>",
    "benefits": ["<benefit1>", "<benefit2>", ...]
  }},
  "breathing_exercise": {{
    "name": "<name>",
    "instructions": "<instructions>",
    "repetitions": <number>,
    "duration_minutes": <number>
  }},
  "mindfulness_tip": "<tip text>",
  "meditation_streak": <number>
}}"""


def load_meditations() -> List[Dict]:
    """Load meditations from JSON file"""
    try:
        with open(MEDITATIONS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading meditations: {e}")
        return []


def recommend_meditation(
    mood: str,
    stress_level: int,
    available_time: int,
    experience_level: str,
    specific_concerns: Optional[List[str]] = None,
    meditation_streak: int = 0
) -> Dict[str, Any]:
    """
    Recommend meditation session based on user input
    
    Args:
        mood: Current mood
        stress_level: Stress level 1-10
        available_time: Available time in minutes
        experience_level: Experience level
        specific_concerns: Optional list of concerns
        meditation_streak: Current meditation streak
    
    Returns:
        Meditation recommendation dictionary
    """
    meditations = load_meditations()
    
    # Filter meditations
    filtered = []
    for med in meditations:
        # Match duration (within tolerance)
        if abs(med.get("duration_minutes", 0) - available_time) <= 5:
            # Match category based on mood/stress
            category = med.get("category", "")
            matches = False
            
            if stress_level >= 7:
                matches = category in ["Stress Relief", "Anxiety"]
            elif mood.lower() in ["tired", "exhausted"]:
                matches = category == "Sleep"
            elif mood.lower() in ["anxious", "worried"]:
                matches = category == "Anxiety"
            elif mood.lower() in ["energetic", "hyper"]:
                matches = category == "Focus"
            else:
                matches = category in ["Stress Relief", "Breath Awareness"]
            
            # Match experience level
            if matches and med.get("experience_level") == experience_level:
                filtered.append(med)
    
    # If no exact match, relax filters
    if not filtered:
        filtered = [m for m in meditations if abs(m.get("duration_minutes", 0) - available_time) <= 10]
    
    selected_meditation = filtered[0] if filtered else meditations[0] if meditations else None
    
    # Select breathing exercise based on stress level
    breathing_exercises = {
        "low": {
            "name": "Deep Breathing",
            "instructions": "Inhale 4 seconds → Hold 2 seconds → Exhale 6 seconds",
            "repetitions": 8,
            "duration_minutes": 3
        },
        "medium": {
            "name": "Box Breathing",
            "instructions": "Inhale 4 seconds → Hold 4 seconds → Exhale 4 seconds → Hold 4 seconds",
            "repetitions": 10,
            "duration_minutes": 2
        },
        "high": {
            "name": "4-7-8 Breathing",
            "instructions": "Inhale 4 seconds → Hold 7 seconds → Exhale 8 seconds",
            "repetitions": 6,
            "duration_minutes": 5
        }
    }
    
    if stress_level <= 3:
        breathing = breathing_exercises["low"]
    elif stress_level <= 6:
        breathing = breathing_exercises["medium"]
    else:
        breathing = breathing_exercises["high"]
    
    # Generate mindfulness tip
    mindfulness_tips = [
        "When stress rises, pause for 3 deep breaths. Notice the sensation without judgment.",
        "Practice gratitude by naming three things you're thankful for each morning.",
        "Take mindful breaks throughout the day - notice your surroundings with fresh eyes.",
        "When overwhelmed, ground yourself by naming 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste.",
        "Remember: you don't have to react to every thought. Observe them like clouds passing by."
    ]
    
    try:
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.7
        )
        
        meditations_text = json.dumps(selected_meditation, indent=2) if selected_meditation else "None"
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", """
Recommend a meditation for:
- Current Mood: {mood}
- Stress Level: {stress_level}/10
- Available Time: {time} minutes
- Experience Level: {experience}
- Specific Concerns: {concerns}
- Current Streak: {streak} days

Available Meditation:
{meditation}

Provide a personalized recommendation with a breathing exercise and mindfulness tip.
            """)
        ])
        
        response = llm.invoke(prompt.format_messages(
            mood=mood,
            stress_level=stress_level,
            time=available_time,
            experience=experience_level,
            concerns=", ".join(specific_concerns) if specific_concerns else "None",
            streak=meditation_streak,
            meditation=meditations_text
        ))
        
        content = response.content
        # Extract JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        recommendation = json.loads(content)
        
        # Ensure selected meditation is included
        if selected_meditation and not recommendation.get("recommended_meditation"):
            recommendation["recommended_meditation"] = selected_meditation
        
        return recommendation
        
    except Exception as e:
        print(f"Error generating meditation recommendation: {e}")
        # Return fallback
        return {
            "recommended_meditation": selected_meditation if selected_meditation else {
                "name": "Basic Meditation",
                "duration_minutes": available_time,
                "category": "Breath Awareness",
                "audio_link": "https://example.com/meditation.mp3",
                "script_preview": "Find a comfortable position. Close your eyes. Focus on your breath.",
                "benefits": ["Reduces stress", "Improves focus", "Promotes relaxation"]
            },
            "breathing_exercise": breathing,
            "mindfulness_tip": mindfulness_tips[stress_level % len(mindfulness_tips)],
            "meditation_streak": meditation_streak
        }

