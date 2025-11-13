"""Medical Insights Page"""
import streamlit as st
from utils.db_utils import get_user_profile, save_medical_report, get_medical_reports
from agents.medical_agent import analyze_medical_report
import pandas as pd

st.set_page_config(page_title="Medical Insights", page_icon="🏥", layout="wide")

st.title("🏥 Medical Insights")
st.markdown("Analyze your medical reports for general wellness insights")

# Disclaimer
st.warning("""
⚠️ **Important Disclaimer:** This tool provides general wellness information only and is NOT medical advice. 
Always consult with your healthcare provider for any concerns about your health, test results, or treatment decisions.
""")

if "user_id" not in st.session_state:
    st.session_state.user_id = 1

user_profile = get_user_profile(st.session_state.user_id)

if not user_profile:
    st.warning("⚠️ Please complete your profile setup first!")
    st.stop()

# Upload section
st.subheader("📄 Upload Medical Report")
uploaded_file = st.file_uploader("Upload PDF medical report", type=["pdf"])

medical_history = st.text_area(
    "Medical History (optional)",
    help="Any relevant medical history or context"
)

if st.button("🔍 Analyze Report", disabled=not uploaded_file, use_container_width=True):
    if uploaded_file:
        with st.spinner("Analyzing report..."):
            try:
                analysis = analyze_medical_report(
                    pdf_file=uploaded_file,
                    age=user_profile.get("age", 30),
                    gender=user_profile.get("gender", "Other"),
                    medical_history=medical_history
                )
                
                st.session_state.medical_analysis = analysis
                
                # Save to database
                save_medical_report(
                    st.session_state.user_id,
                    analysis,
                    uploaded_file.name
                )
                
                st.success("✅ Report analyzed successfully!")
            except Exception as e:
                st.error(f"Error analyzing report: {e}")

# Display analysis
if "medical_analysis" in st.session_state:
    analysis = st.session_state.medical_analysis
    
    st.subheader("📊 Health Markers Analysis")
    
    health_markers = analysis.get("health_markers", [])
    
    if health_markers:
        # Create DataFrame for table
        df_data = []
        for marker in health_markers:
            df_data.append({
                "Marker": marker.get("marker_name", "N/A"),
                "Your Value": f"{marker.get('value', 0)} {marker.get('unit', '')}",
                "Reference Range": marker.get("reference_range", "N/A"),
                "Status": marker.get("status", "N/A"),
                "Flag": marker.get("flag", "")
            })
        
        df = pd.DataFrame(df_data)
        
        # Color coding
        def color_status(val):
            if val == "Normal":
                return "background-color: #d4edda"
            elif "High" in val or "Low" in val:
                return "background-color: #f8d7da"
            else:
                return ""
        
        styled_df = df.style.applymap(color_status, subset=["Status"])
        st.dataframe(styled_df, use_container_width=True)
    
    # Summary
    st.subheader("📝 Summary")
    st.write(analysis.get("summary", "No summary available."))
    
    # Lifestyle recommendations
    recommendations = analysis.get("lifestyle_recommendations", [])
    if recommendations:
        st.subheader("💡 Lifestyle Recommendations")
        for rec in recommendations:
            st.write(f"- {rec}")
    
    # Disclaimer
    st.subheader("⚠️ Important Reminder")
    disclaimer = analysis.get("disclaimer", "")
    st.info(disclaimer)

# Historical reports
st.subheader("📚 Previous Reports")
reports = get_medical_reports(st.session_state.user_id)

if reports:
    for report in reports:
        with st.expander(f"📄 {report.get('file_name', 'Report')} - {report.get('upload_date', '')}"):
            report_data = report.get("report_data", {})
            if report_data.get("summary"):
                st.write(report_data["summary"])
else:
    st.info("No previous reports. Upload a report to get started!")

