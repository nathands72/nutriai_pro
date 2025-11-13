# NutriAI Pro+ - AI-Powered Holistic Wellness Application

A comprehensive multi-agent AI wellness application that combines fitness planning, nutrition management, medical insights, meditation guidance, and yoga practice into a unified holistic wellness platform.

## Features

### 🏠 Dashboard
- Personalized welcome dashboard
- Quick stats and metrics
- Today's wellness plan overview
- Quick action buttons

### 💪 Fitness Planning
- **BMR & TDEE Calculation** using Mifflin-St Jeor equation
- **Personalized Calorie Targets** based on fitness goals
- **Macro Distribution** (Protein, Carbs, Fats)
- **Weekly Exercise Plans** tailored to:
  - Fitness level (Beginner, Intermediate, Advanced)
  - Available equipment
  - Time constraints
  - Physical limitations

### 🍽️ Nutrition Hub
- **Recipe Recommendations** using FAISS vector search
- **500+ Recipes** in database with:
  - Nutritional information
  - Dietary tags (Vegetarian, Vegan, Gluten-Free, etc.)
  - Cuisine types
  - Difficulty levels
- **Ingredient-based Search** - Find recipes using available ingredients
- **Meal Planning** that matches macro targets
- **Shopping List Generation**

### 🏥 Medical Insights
- **PDF Report Parsing** using pdfplumber
- **Health Marker Extraction**:
  - Blood glucose, HbA1c
  - Cholesterol (Total, LDL, HDL)
  - Triglycerides
  - Blood pressure
  - BMI, Hemoglobin, Vitamin D, Thyroid
- **Reference Range Comparison**
- **Lifestyle Recommendations**
- ⚠️ **Important:** Not medical advice - for informational purposes only

### 🧘 Meditation Hub
- **105+ Meditation Scripts** across categories:
  - Stress Relief
  - Sleep
  - Focus
  - Anxiety
  - Loving-Kindness
  - Body Scan
  - Breath Awareness
- **Mood-based Recommendations**
- **Breathing Exercises** (Box Breathing, 4-7-8, etc.)
- **Meditation Streak Tracking**
- **Mindfulness Tips**

### 🕉️ Yoga Studio
- **100+ Yoga Asanas** with:
  - Sanskrit and English names
  - Difficulty levels
  - Benefits and precautions
  - Video links
  - Modifications for beginners
- **Personalized Sequences** based on:
  - Fitness level
  - Goals (Flexibility, Strength, Relaxation, Balance, Energy)
  - Available time
  - Time of day (Morning/Evening)
- **Physical Limitation Support**

### 📊 Progress Tracking
- Weight tracking with charts
- Activity heatmap
- Workout completion tracking
- Meditation streak
- Achievement system
- Weekly summaries

### ⚙️ Settings
- Profile management
- API configuration
- Data export (JSON, CSV)
- Preferences

## Technology Stack

- **Frontend**: Streamlit (multi-page application)
- **Language**: Python 3.10+
- **AI Orchestration**: LangChain + LangGraph
- **Vector Database**: FAISS (recipe search)
- **LLM**: OpenAI API (configurable)
- **PDF Processing**: pdfplumber
- **Database**: SQLite
- **Visualization**: Plotly
- **Embeddings**: sentence-transformers (all-MiniLM-L6-v2)

## Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd nutriai_pro_plus
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   Create a `.env` file in the root directory:
   ```bash
   OPENAI_API_KEY=your_openai_api_key_here
   OPENAI_MODEL=gpt-4
   ```

5. **Initialize database**
   ```bash
   python database/init_db.py
   ```

6. **Generate data files** (if not already present)
   ```bash
   python data/generate_data.py
   ```

7. **Build FAISS index** (optional, will build on first run)
   ```bash
   python -c "from utils.vector_db import get_vector_db; db = get_vector_db(); db.build_index()"
   ```

## Usage

1. **Run the application**
   ```bash
   streamlit run app.py
   ```

2. **Access the application**
   - Open your browser to `http://localhost:8501`

3. **Getting Started**
   - Complete your profile setup (Profile Setup page)
   - Generate your fitness plan (Fitness Plan page)
   - Explore nutrition recommendations (Nutrition Hub)
   - Track your progress (Progress page)

## Project Structure

```
nutriai_pro_plus/
├── app.py                          # Main entry point
├── requirements.txt
├── .env                            # API keys (git-ignored)
├── config.py                       # App configuration
│
├── agents/
│   ├── fitness_agent.py           # Fitness planning agent
│   ├── nutrition_agent.py         # Nutrition & recipe agent
│   ├── medical_agent.py           # Medical insights agent
│   ├── meditation_agent.py        # Meditation agent
│   ├── yoga_agent.py              # Yoga agent
│   └── coordinator.py             # Wellness coordinator
│
├── utils/
│   ├── calculators.py             # BMR, TDEE, macros
│   ├── pdf_parser.py              # PDF parsing
│   ├── vector_db.py               # FAISS operations
│   ├── validators.py              # Input validation
│   ├── embeddings.py              # Embedding utilities
│   └── db_utils.py                # Database utilities
│
├── pages/
│   ├── 1_🏠_Dashboard.py
│   ├── 2_👤_Profile_Setup.py
│   ├── 3_💪_Fitness_Plan.py
│   ├── 4_🍽️_Nutrition_Hub.py
│   ├── 5_🏥_Medical_Insights.py
│   ├── 6_🧘_Meditation.py
│   ├── 7_🕉️_Yoga_Studio.py
│   ├── 8_📊_Progress.py
│   └── 9_⚙️_Settings.py
│
├── data/
│   ├── recipes.json               # Recipe database (500+ recipes)
│   ├── meditations.json           # Meditation scripts (105+)
│   ├── yoga_asanas.json           # Yoga asanas (100+)
│   └── generate_data.py           # Data generation script
│
├── database/
│   ├── users.db                   # SQLite database
│   └── init_db.py                 # Database initialization
│
├── workflows/
│   └── wellness_graph.py          # LangGraph workflow
│
└── components/
    ├── charts.py                  # Plotly charts
    ├── forms.py                   # Form components
    └── cards.py                   # Card components
```

## Multi-Agent System

The application uses 6 specialized AI agents:

1. **Fitness Planning Agent**: Calculates BMR, TDEE, calorie targets, and creates exercise plans
2. **Nutrition & Recipe Agent**: Recommends recipes using vector search and matches macro targets
3. **Medical Insights Agent**: Parses medical reports and provides general wellness insights
4. **Meditation & Mindfulness Agent**: Recommends meditation sessions based on mood and stress
5. **Yoga Practice Agent**: Creates personalized yoga sequences
6. **Wellness Coordinator**: Synthesizes all outputs into a unified daily plan

All agents are orchestrated using LangGraph for workflow management.

## Database Schema

The application uses SQLite with the following tables:
- `users` - User profiles
- `daily_plans` - Daily wellness plans
- `progress_logs` - Progress tracking
- `medical_reports` - Medical report history
- `achievements` - Achievement tracking

## API Requirements

- **OpenAI API Key**: Required for LLM-powered features
  - Models supported: gpt-4, gpt-4-turbo, gpt-3.5-turbo
  - Configure in `.env` file or Settings page

## Medical Disclaimer

⚠️ **Important**: The medical insights feature provides general wellness information only and is NOT medical advice. Always consult with healthcare professionals for:
- Medical diagnosis
- Treatment decisions
- Health concerns
- Questions about test results

The application focuses on lifestyle modifications (diet, exercise, stress management) and should complement, not replace, professional medical care.

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Support

[Add support information here]

