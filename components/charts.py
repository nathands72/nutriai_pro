"""Chart components using Plotly"""
import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict
import pandas as pd


def create_weight_chart(weight_data: List[Dict]) -> go.Figure:
    """Create weight progress line chart"""
    if not weight_data:
        return create_empty_chart("Weight Progress")
    
    df = pd.DataFrame(weight_data)
    df['date'] = pd.to_datetime(df['date'])
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['date'],
        y=df['weight_kg'],
        mode='lines+markers',
        name='Weight',
        line=dict(color='#1f77b4', width=2)
    ))
    
    fig.update_layout(
        title="Weight Progress Over Time",
        xaxis_title="Date",
        yaxis_title="Weight (kg)",
        template="plotly_white",
        height=400
    )
    
    return fig


def create_macro_chart(protein: float, carbs: float, fats: float, targets: Dict) -> go.Figure:
    """Create macro distribution pie chart"""
    labels = ['Protein', 'Carbs', 'Fats']
    values = [
        (protein / targets.get('protein_grams', 1)) * 100,
        (carbs / targets.get('carbs_grams', 1)) * 100,
        (fats / targets.get('fats_grams', 1)) * 100
    ]
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        hole=0.4,
        marker_colors=['#FF6B6B', '#4ECDC4', '#FFE66D']
    )])
    
    fig.update_layout(
        title="Macro Distribution",
        template="plotly_white",
        height=300
    )
    
    return fig


def create_activity_heatmap(activity_data: List[Dict]) -> go.Figure:
    """Create activity heatmap calendar"""
    if not activity_data:
        return create_empty_chart("Activity Heatmap")
    
    df = pd.DataFrame(activity_data)
    df['date'] = pd.to_datetime(df['date'])
    df['week'] = df['date'].dt.isocalendar().week
    df['day'] = df['date'].dt.dayofweek
    df['year'] = df['date'].dt.year
    
    # Calculate activity score
    df['activity_score'] = (
        df.get('workout_completed', 0) * 3 +
        df.get('meditation_completed', 0) * 2 +
        df.get('yoga_completed', 0) * 2
    )
    
    pivot = df.pivot_table(
        values='activity_score',
        index='week',
        columns='day',
        aggfunc='sum',
        fill_value=0
    )
    
    fig = go.Figure(data=go.Heatmap(
        z=pivot.values,
        x=['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
        y=pivot.index,
        colorscale='Greens'
    ))
    
    fig.update_layout(
        title="Activity Heatmap",
        xaxis_title="Day of Week",
        yaxis_title="Week",
        template="plotly_white",
        height=400
    )
    
    return fig


def create_workout_completion_chart(weekly_data: List[Dict]) -> go.Figure:
    """Create weekly workout completion bar chart"""
    if not weekly_data:
        return create_empty_chart("Workout Completion")
    
    df = pd.DataFrame(weekly_data)
    
    fig = go.Figure(data=go.Bar(
        x=df['week'],
        y=df['completed'],
        marker_color='#1f77b4'
    ))
    
    fig.update_layout(
        title="Weekly Workout Completion",
        xaxis_title="Week",
        yaxis_title="Workouts Completed",
        template="plotly_white",
        height=300
    )
    
    return fig


def create_empty_chart(title: str) -> go.Figure:
    """Create empty chart placeholder"""
    fig = go.Figure()
    fig.add_annotation(
        text="No data available yet",
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=16)
    )
    fig.update_layout(
        title=title,
        template="plotly_white",
        height=300
    )
    return fig

