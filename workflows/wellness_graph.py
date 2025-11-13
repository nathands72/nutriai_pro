"""LangGraph workflow for wellness coordination"""
from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from agents.fitness_agent import generate_fitness_plan
from agents.nutrition_agent import generate_meal_plan
from agents.medical_agent import analyze_medical_report
from agents.meditation_agent import recommend_meditation
from agents.yoga_agent import recommend_yoga_sequence
from agents.coordinator import synthesize_wellness_plan


class WellnessState(TypedDict):
    """State for wellness workflow"""
    user_profile: Dict[str, Any]
    user_input: Dict[str, Any]
    fitness_plan: Optional[Dict[str, Any]]
    meal_plan: Optional[Dict[str, Any]]
    medical_insights: Optional[Dict[str, Any]]
    meditation_recommendation: Optional[Dict[str, Any]]
    yoga_sequence: Optional[Dict[str, Any]]
    daily_summary: Optional[Dict[str, Any]]
    errors: List[str]


def process_user_input(state: WellnessState) -> WellnessState:
    """Process and validate user input"""
    errors = []
    
    try:
        user_input = state.get("user_input", {})
        user_profile = state.get("user_profile", {})
        
        # Validate required fields
        if not user_profile:
            errors.append("User profile not found")
        
        # Merge user_input with user_profile
        processed_profile = {**user_profile, **user_input}
        state["user_profile"] = processed_profile
        
    except Exception as e:
        errors.append(f"Error processing input: {str(e)}")
    
    state["errors"] = errors
    return state


def run_fitness_agent(state: WellnessState) -> WellnessState:
    """Run fitness planning agent"""
    try:
        user_profile = state.get("user_profile", {})
        
        required_fields = ["age", "gender", "height_cm", "weight_kg", "activity_level", "fitness_goal"]
        if all(field in user_profile for field in required_fields):
            fitness_plan = generate_fitness_plan(user_profile)
            state["fitness_plan"] = fitness_plan
        else:
            state["errors"].append("Missing required fields for fitness plan")
    except Exception as e:
        state["errors"].append(f"Fitness agent error: {str(e)}")
    
    return state


def run_nutrition_agent(state: WellnessState) -> WellnessState:
    """Run nutrition agent"""
    try:
        user_input = state.get("user_input", {})
        fitness_plan = state.get("fitness_plan", {})
        
        # Get nutrition requirements from fitness plan
        calorie_target = fitness_plan.get("daily_calories", 2000)
        macros = fitness_plan.get("macros", {"protein_grams": 150, "carbs_grams": 200, "fats_grams": 65})
        
        meal_plan = generate_meal_plan(
            available_ingredients=user_input.get("available_ingredients", []),
            calorie_target=calorie_target,
            macro_targets=macros,
            dietary_restrictions=user_input.get("dietary_restrictions", []),
            cuisine_preferences=user_input.get("cuisine_preferences", []),
            cooking_skill=user_input.get("cooking_skill", "Beginner"),
            time_available=user_input.get("cooking_time", 30),
            num_meals=user_input.get("num_meals", 3)
        )
        state["meal_plan"] = meal_plan
    except Exception as e:
        state["errors"].append(f"Nutrition agent error: {str(e)}")
    
    return state


def run_medical_agent(state: WellnessState) -> WellnessState:
    """Run medical insights agent"""
    try:
        user_input = state.get("user_input", {})
        user_profile = state.get("user_profile", {})
        
        if user_input.get("medical_report"):
            medical_insights = analyze_medical_report(
                pdf_file=user_input["medical_report"],
                age=user_profile.get("age", 30),
                gender=user_profile.get("gender", "Other"),
                medical_history=user_input.get("medical_history", "")
            )
            state["medical_insights"] = medical_insights
    except Exception as e:
        state["errors"].append(f"Medical agent error: {str(e)}")
    
    return state


def run_meditation_agent(state: WellnessState) -> WellnessState:
    """Run meditation agent"""
    try:
        user_input = state.get("user_input", {})
        
        if user_input.get("mood") or user_input.get("stress_level"):
            meditation_rec = recommend_meditation(
                mood=user_input.get("mood", "Calm"),
                stress_level=user_input.get("stress_level", 5),
                available_time=user_input.get("meditation_time", 10),
                experience_level=user_input.get("meditation_experience", "Beginner"),
                specific_concerns=user_input.get("specific_concerns", []),
                meditation_streak=user_input.get("meditation_streak", 0)
            )
            state["meditation_recommendation"] = meditation_rec
    except Exception as e:
        state["errors"].append(f"Meditation agent error: {str(e)}")
    
    return state


def run_yoga_agent(state: WellnessState) -> WellnessState:
    """Run yoga agent"""
    try:
        user_input = state.get("user_input", {})
        user_profile = state.get("user_profile", {})
        
        yoga_requested = user_input.get("yoga_requested", True)
        
        if yoga_requested:
            yoga_sequence = recommend_yoga_sequence(
                fitness_level=user_profile.get("fitness_level", "Beginner"),
                physical_limitations=user_input.get("physical_limitations"),
                goal=user_input.get("yoga_goal", "Flexibility"),
                available_time=user_input.get("yoga_time", 20),
                time_of_day=user_input.get("time_of_day", "Morning")
            )
            state["yoga_sequence"] = yoga_sequence
    except Exception as e:
        state["errors"].append(f"Yoga agent error: {str(e)}")
    
    return state


def synthesize_plan(state: WellnessState) -> WellnessState:
    """Synthesize all outputs using coordinator"""
    try:
        user_profile = state.get("user_profile", {})
        user_name = user_profile.get("name", "User")
        
        daily_summary = synthesize_wellness_plan(
            user_name=user_name,
            fitness_plan=state.get("fitness_plan", {}),
            meal_plan=state.get("meal_plan", {}),
            medical_insights=state.get("medical_insights"),
            meditation_recommendation=state.get("meditation_recommendation"),
            yoga_sequence=state.get("yoga_sequence")
        )
        state["daily_summary"] = daily_summary
    except Exception as e:
        state["errors"].append(f"Coordinator error: {str(e)}")
    
    return state


def should_route_to_coordinator(state: WellnessState) -> str:
    """Determine if we should route to coordinator"""
    # Check if all active agents have completed
    fitness_plan = state.get("fitness_plan")
    meal_plan = state.get("meal_plan")
    user_input = state.get("user_input", {})
    
    # Fitness and nutrition are always required
    if not fitness_plan or not meal_plan:
        # Check which agents still need to run
        if not fitness_plan:
            return "fitness_agent"
        if not meal_plan:
            return "nutrition_agent"
    
    # Optional agents
    if user_input.get("medical_report") and not state.get("medical_insights"):
        return "medical_agent"
    
    if (user_input.get("mood") or user_input.get("stress_level")) and not state.get("meditation_recommendation"):
        return "meditation_agent"
    
    if user_input.get("yoga_requested", True) and not state.get("yoga_sequence"):
        return "yoga_agent"
    
    # All done, go to coordinator
    return "coordinator"


def create_wellness_graph() -> StateGraph:
    """Create and configure wellness workflow graph"""
    workflow = StateGraph(WellnessState)
    
    # Add nodes
    workflow.add_node("input_processing", process_user_input)
    workflow.add_node("fitness_agent", run_fitness_agent)
    workflow.add_node("nutrition_agent", run_nutrition_agent)
    workflow.add_node("medical_agent", run_medical_agent)
    workflow.add_node("meditation_agent", run_meditation_agent)
    workflow.add_node("yoga_agent", run_yoga_agent)
    workflow.add_node("coordinator", synthesize_plan)
    
    # Set entry point
    workflow.set_entry_point("input_processing")
    
    # Always start with fitness agent after input processing
    workflow.add_edge("input_processing", "fitness_agent")
    
    # After fitness, go to nutrition
    workflow.add_edge("fitness_agent", "nutrition_agent")
    
    # After nutrition, conditionally route to other agents or coordinator
    workflow.add_conditional_edges(
        "nutrition_agent",
        should_route_to_coordinator,
        {
            "medical_agent": "medical_agent",
            "meditation_agent": "meditation_agent",
            "yoga_agent": "yoga_agent",
            "coordinator": "coordinator"
        }
    )
    
    # Optional agents route back to conditional check
    workflow.add_conditional_edges(
        "medical_agent",
        should_route_to_coordinator,
        {
            "meditation_agent": "meditation_agent",
            "yoga_agent": "yoga_agent",
            "coordinator": "coordinator"
        }
    )
    
    workflow.add_conditional_edges(
        "meditation_agent",
        should_route_to_coordinator,
        {
            "yoga_agent": "yoga_agent",
            "coordinator": "coordinator"
        }
    )
    
    workflow.add_edge("yoga_agent", "coordinator")
    
    # Coordinator ends
    workflow.add_edge("coordinator", END)
    
    return workflow.compile()


def run_wellness_workflow(user_profile: Dict, user_input: Dict) -> Dict:
    """
    Run the complete wellness workflow
    
    Args:
        user_profile: User profile dictionary
        user_input: User input dictionary
    
    Returns:
        Complete wellness plan dictionary
    """
    graph = create_wellness_graph()
    
    initial_state: WellnessState = {
        "user_profile": user_profile,
        "user_input": user_input,
        "fitness_plan": None,
        "meal_plan": None,
        "medical_insights": None,
        "meditation_recommendation": None,
        "yoga_sequence": None,
        "daily_summary": None,
        "errors": []
    }
    
    result = graph.invoke(initial_state)
    
    return result.get("daily_summary", {})

