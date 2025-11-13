"""Medical Insights Agent"""
import json
from typing import Dict, List, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from utils.pdf_parser import extract_text_from_pdf, parse_health_markers
from config import OPENAI_API_KEY, OPENAI_MODEL

SYSTEM_PROMPT = """You are a health information specialist (NOT a doctor). Help users understand their medical reports in plain language.

Given parsed medical report data, summarize key health markers, identify values outside normal ranges, and provide general wellness context.

CRITICAL RULES:
- ALWAYS include disclaimers that this is NOT medical advice
- NEVER diagnose conditions
- NEVER prescribe treatments
- ALWAYS recommend consulting healthcare professionals for concerning values
- Focus on lifestyle modifications (diet, exercise, stress management)
- Use encouraging, non-alarmist language

Output your response ONLY as valid JSON matching the specified schema:
{{
  "health_markers": [
    {{
      "marker_name": "<name>",
      "value": <number>,
      "unit": "<unit>",
      "reference_range": "<range>",
      "status": "Normal|High|Low|Borderline High|Borderline Low",
      "flag": "✓|⚠"
    }}
  ],
  "summary": "<summary text>",
  "lifestyle_recommendations": ["<recommendation1>", "<recommendation2>", ...],
  "disclaimer": "<disclaimer text>"
}}"""


def analyze_medical_report(
    pdf_file,
    age: int,
    gender: str,
    medical_history: str = ""
) -> Dict[str, Any]:
    """
    Analyze medical report PDF and provide insights
    
    Args:
        pdf_file: Uploaded PDF file object
        age: User's age
        gender: User's gender
        medical_history: Optional medical history text
    
    Returns:
        Analysis results dictionary
    """
    # Extract and parse PDF
    text = extract_text_from_pdf(pdf_file)
    health_markers = parse_health_markers(text)
    
    # Prepare summary
    normal_count = sum(1 for m in health_markers if m.get("status") == "Normal")
    high_count = sum(1 for m in health_markers if "High" in m.get("status", ""))
    low_count = sum(1 for m in health_markers if "Low" in m.get("status", ""))
    
    summary_text = f"{normal_count} markers within normal range"
    if high_count > 0:
        summary_text += f", {high_count} high"
    if low_count > 0:
        summary_text += f", {low_count} low"
    
    try:
        llm = ChatOpenAI(
            model=OPENAI_MODEL,
            api_key=OPENAI_API_KEY,
            temperature=0.3  # Lower temperature for medical content
        )
        
        markers_text = json.dumps(health_markers, indent=2)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("human", """
Analyze the following medical report data for a {age}-year-old {gender}:

Health Markers Found:
{markers}

Medical History: {history}

Provide:
1. A summary of findings
2. Lifestyle recommendations for any values outside normal ranges
3. Clear disclaimers about not providing medical advice

Focus on general wellness guidance only. Never diagnose or prescribe.
            """)
        ])
        
        response = llm.invoke(prompt.format_messages(
            age=age,
            gender=gender,
            markers=markers_text,
            history=medical_history if medical_history else "None provided"
        ))
        
        content = response.content
        # Extract JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        analysis = json.loads(content)
        
        # Merge parsed markers with LLM analysis
        analysis["health_markers"] = health_markers
        analysis["summary"] = summary_text if not analysis.get("summary") else analysis["summary"]
        
        # Ensure disclaimer is present
        if not analysis.get("disclaimer"):
            analysis["disclaimer"] = (
                "This analysis is for informational purposes only and is NOT medical advice. "
                "Please consult your healthcare provider for any concerning values or questions about your health."
            )
        
        return analysis
        
    except Exception as e:
        print(f"Error analyzing medical report: {e}")
        # Return fallback analysis
        return {
            "health_markers": health_markers,
            "summary": summary_text,
            "lifestyle_recommendations": [
                "Maintain a balanced diet rich in fruits and vegetables",
                "Engage in regular physical activity",
                "Get adequate sleep (7-9 hours per night)",
                "Manage stress through mindfulness or meditation",
                "Stay hydrated throughout the day"
            ],
            "disclaimer": (
                "This analysis is for informational purposes only and is NOT medical advice. "
                "Please consult your healthcare provider for any concerning values or questions about your health."
            )
        }

