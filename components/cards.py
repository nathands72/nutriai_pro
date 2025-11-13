"""Card components for Streamlit"""
import streamlit as st


def metric_card(title: str, value: str, delta: str = None, help_text: str = None):
    """Display a metric card"""
    col1, col2 = st.columns([3, 1])
    with col1:
        st.metric(label=title, value=value, delta=delta, help=help_text)


def info_card(title: str, content: str, icon: str = "ℹ️"):
    """Display an info card"""
    with st.container():
        st.markdown(f"""
        <div style="
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #f0f2f6;
            border-left: 4px solid #1f77b4;
            margin: 0.5rem 0;
        ">
            <strong>{icon} {title}</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)


def warning_card(title: str, content: str):
    """Display a warning card"""
    with st.container():
        st.markdown(f"""
        <div style="
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #fff4e6;
            border-left: 4px solid #ff9800;
            margin: 0.5rem 0;
        ">
            <strong>⚠️ {title}</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)


def success_card(title: str, content: str):
    """Display a success card"""
    with st.container():
        st.markdown(f"""
        <div style="
            padding: 1rem;
            border-radius: 0.5rem;
            background-color: #e8f5e9;
            border-left: 4px solid #4caf50;
            margin: 0.5rem 0;
        ">
            <strong>✓ {title}</strong><br>
            {content}
        </div>
        """, unsafe_allow_html=True)

