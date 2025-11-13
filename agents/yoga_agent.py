"""Yoga Practice Agent"""
import json
from typing import Dict, List, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config import OPENAI_API_KEY, OPENAI_MODEL, YOGA_ASANAS_FILE

SYSTEM_PROMPT = """You are a certified yoga instructor with 10 years of experience. Create safe, effective yoga sequences tailored to the user's level and goals.

Select asanas from the database that match the user's fitness level, time available, and specific goal. Ensure proper progression from warm-up to peak poses to cool-down.

Consider any physical limitations and provide modifications. Include breathing instructions (pranayama).

For morning sequences, focus on energizing poses. For evening, focus on relaxation. Always prioritize safety.

Output your response ONLY as valid JSON matching the specified schema:
{{
  "sequence_name": "<name>",
  "total_duration_minutes": <number>,
  "asanas": [
    {{
      "asana_name": "<name>",
      "duration_seconds": <number>,
      "video_link": "<url>",
      "instructions": "<instructions>",
      "breathing": "<breathing guide>",
      "benefits": ["<benefit1>", "<benefit2>", ...],
      "modifications": "<modifications>"
    }}
  ],
  "warmup": "<warmup description>",
  "cooldown": "<cooldown description>",
  "safety_note": "<safety note>"
}}"""


def load_yoga_asanas() -> List[Dict]:
    """Load yoga asanas from JSON file"""
    try:
        with open(YOGA_ASANAS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading yoga asanas: {e}")
        return []


def recommend_yoga_sequence(
    fitness_level: str,
    physical_limitations: Optional[str],
    goal: str,
    available_time: int,
    time_of_day: str
) -> Dict[str, Any]:
    """
    Recommend yoga sequence based on user input
    
    Args:
        fitness_level: Fitness level (Beginner, Intermediate, Advanced)
        physical_limitations: Optional physical limitations
        goal: Yoga goal (Flexibility, Strength, Relaxation, Balance, Energy)
        available_time: Available time in minutes
        time_of_day: Time of day (Morning, Afternoon, Evening)
    
    Returns:
        Yoga sequence dictionary
    """
    asanas = load_yoga_asanas()
    
    # Filter asanas by difficulty and goal
    filtered = []
    for asana in asanas:
        matches = True
        
        # Match difficulty
        if asana.get("difficulty") != fitness_level:
            # Allow one level difference
            difficulty_order = ["Beginner", "Intermediate", "Advanced"]
            current_idx = difficulty_order.index(fitness_level)
            asana_idx = difficulty_order.index(asana.get("difficulty", "Beginner"))
            if abs(current_idx - asana_idx) > 1:
                matches = False
        
        # Match category/goal
        category = asana.get("category", "")
        if goal == "Flexibility" and "Flexibility" not in category:
            if fitness_level != "Beginner":  # Allow more flexibility for beginners
                matches = False
        elif goal == "Strength" and "Strength" not in category:
            if fitness_level != "Beginner":
                matches = False
        elif goal == "Relaxation" and category not in ["Restorative", "Flexibility"]:
            if fitness_level != "Beginner":
                matches = False
        elif goal == "Balance" and "Balance" not in category:
            if fitness_level != "Beginner":
                matches = False
        
        # Check physical limitations
        if physical_limitations:
            precautions = asana.get("precautions", "").lower()
            limitations = physical_limitations.lower()
            if any(lim in precautions for lim in limitations.split()):
                matches = False
        
        if matches:
            filtered.append(asana)
    
    # Select sequence based on time
    target_duration = available_time * 60  # Convert to seconds
    selected_asanas = []
    total_duration = 0
    
    # Add warmup (2 minutes)
    warmup_time = 120
    total_duration += warmup_time
    
    # Add cooldown (2 minutes)
    cooldown_time = 120
    total_duration += cooldown_time
    
    # Select asanas to fill remaining time
    remaining_time = target_duration - total_duration
    
    for asana in filtered:
        duration = asana.get("duration_seconds", 60)
        if total_duration + duration <= target_duration:
            selected_asanas.append(asana)
            total_duration += duration
        if len(selected_asanas) >= 10:  # Limit sequence length
            break
    
    try:
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.7
        )
        
        asanas_text = json.dumps(selected_asanas[:8], indent=2)  # Limit for prompt
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", """
Create a yoga sequence for:
- Fitness Level: {level}
- Physical Limitations: {limitations}
- Goal: {goal}
- Available Time: {time} minutes
- Time of Day: {time_of_day}

Selected Asanas:
{asanas}

Create a complete sequence with warmup, asanas in proper order, cooldown, and safety notes.
            """)
        ])
        
        response = llm.invoke(prompt.format_messages(
            level=fitness_level,
            limitations=physical_limitations if physical_limitations else "None",
            goal=goal,
            time=available_time,
            time_of_day=time_of_day,
            asanas=asanas_text
        ))
        
        content = response.content
        # Extract JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        sequence = json.loads(content)
        
        # Ensure selected asanas are included
        if selected_asanas and not sequence.get("asanas"):
            sequence["asanas"] = selected_asanas[:8]
        
        return sequence
        
    except Exception as e:
        print(f"Error generating yoga sequence: {e}")
        # Return fallback sequence
        return {
            "sequence_name": f"{goal} Yoga Sequence - {time_of_day}",
            "total_duration_minutes": available_time,
            "asanas": selected_asanas[:8] if selected_asanas else [],
            "warmup": "3 minutes of gentle neck and shoulder rolls, cat-cow stretches",
            "cooldown": "5 minutes Savasana (Corpse Pose)",
            "safety_note": "Stop if you experience pain. Breathe deeply throughout. Listen to your body."
        }

