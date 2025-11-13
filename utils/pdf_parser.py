"""PDF parsing utilities for medical reports"""
import re
import pdfplumber
from typing import Dict, List, Optional


def extract_text_from_pdf(pdf_file) -> str:
    """
    Extract text from uploaded PDF file
    
    Args:
        pdf_file: Uploaded PDF file object
    
    Returns:
        Extracted text as string
    """
    text = ""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
    return text


def parse_health_markers(text: str) -> List[Dict]:
    """
    Parse health markers from medical report text
    
    Args:
        text: Extracted text from PDF
    
    Returns:
        List of parsed health markers
    """
    markers = []
    
    # Reference ranges
    reference_ranges = {
        "blood_glucose": {"normal": (70, 100), "unit": "mg/dL", "name": "Blood Glucose (Fasting)"},
        "hba1c": {"normal": (0, 5.7), "unit": "%", "name": "HbA1c"},
        "total_cholesterol": {"normal": (0, 200), "unit": "mg/dL", "name": "Total Cholesterol"},
        "ldl": {"normal": (0, 100), "unit": "mg/dL", "name": "LDL Cholesterol"},
        "hdl_male": {"normal": (40, 999), "unit": "mg/dL", "name": "HDL Cholesterol (Male)"},
        "hdl_female": {"normal": (50, 999), "unit": "mg/dL", "name": "HDL Cholesterol (Female)"},
        "triglycerides": {"normal": (0, 150), "unit": "mg/dL", "name": "Triglycerides"},
        "systolic_bp": {"normal": (0, 120), "unit": "mmHg", "name": "Systolic Blood Pressure"},
        "diastolic_bp": {"normal": (0, 80), "unit": "mmHg", "name": "Diastolic Blood Pressure"},
        "bmi": {"normal": (18.5, 24.9), "unit": "", "name": "BMI"},
        "hemoglobin": {"normal": (12, 18), "unit": "g/dL", "name": "Hemoglobin"},
        "vitamin_d": {"normal": (30, 100), "unit": "ng/mL", "name": "Vitamin D"},
        "tsh": {"normal": (0.4, 4.0), "unit": "mIU/L", "name": "TSH"},
    }
    
    # Patterns for extraction
    patterns = {
        "blood_glucose": [
            r"glucose[:\s]+([\d.]+)\s*mg/dL",
            r"blood\s+glucose[:\s]+([\d.]+)\s*mg/dL",
            r"fasting\s+glucose[:\s]+([\d.]+)\s*mg/dL",
        ],
        "hba1c": [
            r"HbA1c[:\s]+([\d.]+)\s*%",
            r"HbA1c[:\s]+([\d.]+)",
            r"Hemoglobin\s+A1c[:\s]+([\d.]+)\s*%",
        ],
        "total_cholesterol": [
            r"total\s+cholesterol[:\s]+([\d.]+)\s*mg/dL",
            r"cholesterol[:\s]+([\d.]+)\s*mg/dL",
        ],
        "ldl": [
            r"LDL[:\s]+([\d.]+)\s*mg/dL",
            r"LDL\s+cholesterol[:\s]+([\d.]+)\s*mg/dL",
        ],
        "hdl_male": [
            r"HDL[:\s]+([\d.]+)\s*mg/dL",
            r"HDL\s+cholesterol[:\s]+([\d.]+)\s*mg/dL",
        ],
        "hdl_female": [
            r"HDL[:\s]+([\d.]+)\s*mg/dL",
            r"HDL\s+cholesterol[:\s]+([\d.]+)\s*mg/dL",
        ],
        "triglycerides": [
            r"triglycerides[:\s]+([\d.]+)\s*mg/dL",
            r"Triglycerides[:\s]+([\d.]+)\s*mg/dL",
        ],
        "systolic_bp": [
            r"blood\s+pressure[:\s]+([\d]+)\s*/\s*([\d]+)",
            r"BP[:\s]+([\d]+)\s*/\s*([\d]+)",
        ],
        "diastolic_bp": [
            r"blood\s+pressure[:\s]+([\d]+)\s*/\s*([\d]+)",
            r"BP[:\s]+([\d]+)\s*/\s*([\d]+)",
        ],
        "bmi": [
            r"BMI[:\s]+([\d.]+)",
            r"Body\s+Mass\s+Index[:\s]+([\d.]+)",
        ],
        "hemoglobin": [
            r"hemoglobin[:\s]+([\d.]+)\s*g/dL",
            r"Hb[:\s]+([\d.]+)\s*g/dL",
        ],
        "vitamin_d": [
            r"vitamin\s+D[:\s]+([\d.]+)\s*ng/mL",
            r"25-OH\s+Vitamin\s+D[:\s]+([\d.]+)\s*ng/mL",
        ],
        "tsh": [
            r"TSH[:\s]+([\d.]+)\s*mIU/L",
            r"Thyroid\s+Stimulating\s+Hormone[:\s]+([\d.]+)\s*mIU/L",
        ],
    }
    
    # Extract values
    for marker_key, pattern_list in patterns.items():
        for pattern in pattern_list:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                if marker_key in ["systolic_bp", "diastolic_bp"]:
                    systolic = float(match.group(1))
                    diastolic = float(match.group(2))
                    # Add both systolic and diastolic
                    markers.append(create_marker_entry(
                        reference_ranges["systolic_bp"], systolic
                    ))
                    markers.append(create_marker_entry(
                        reference_ranges["diastolic_bp"], diastolic
                    ))
                    break
                else:
                    value = float(match.group(1))
                    ref_info = reference_ranges.get(marker_key, {})
                    markers.append(create_marker_entry(ref_info, value))
                    break
    
    return markers


def create_marker_entry(ref_info: Dict, value: float) -> Dict:
    """Create a health marker dictionary entry"""
    normal_min, normal_max = ref_info.get("normal", (0, 100))
    unit = ref_info.get("unit", "")
    name = ref_info.get("name", "Unknown")
    
    if normal_min <= value <= normal_max:
        status = "Normal"
        flag = "✓"
    elif value < normal_min:
        status = "Low"
        flag = "⚠"
    else:
        status = "High"
        flag = "⚠"
    
    return {
        "marker_name": name,
        "value": value,
        "unit": unit,
        "reference_range": f"{normal_min}-{normal_max}" if normal_min > 0 else f"<{normal_max}",
        "status": status,
        "flag": flag
    }

