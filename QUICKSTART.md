# Quick Start Guide - NutriAI Pro+

## Prerequisites

- Python 3.10 or higher
- OpenAI API key

## Setup Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up Environment Variables

Create a `.env` file in the root directory:

```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4
```

### 3. Initialize Database

The database will be initialized automatically on first run, or manually:

```bash
python -c "import sys; sys.path.insert(0, '.'); from database.init_db import init_database; init_database()"
```

### 4. Generate Data Files (if needed)

The data files should already be generated, but if needed:

```bash
python data/generate_data.py
```

### 5. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at `http://localhost:8501`

## First Time Setup

1. **Complete Profile Setup**
   - Navigate to "👤 Profile Setup" page
   - Fill in all required fields:
     - Personal information (name, age, gender, height, weight)
     - Fitness information (activity level, fitness goal, level)
     - Dietary preferences
     - Wellness preferences
   - Click "Save Profile"

2. **Generate Fitness Plan**
   - Go to "💪 Fitness Plan" page
   - Click "🔄 Generate/Refresh Workout Plan"
   - View your personalized calorie targets and workout plan

3. **Explore Features**
   - **Nutrition Hub**: Enter available ingredients to get recipe recommendations
   - **Meditation**: Complete mood check-in to get meditation recommendations
   - **Yoga Studio**: Set preferences to get personalized yoga sequences
   - **Progress**: Track your wellness journey over time

## Troubleshooting

### Import Errors

If you encounter import errors, make sure you're running commands from the project root directory:

```bash
cd c:\cursor\nutriai_pro
```

### FAISS Index Issues

If recipe search doesn't work, build the FAISS index:

```python
from utils.vector_db import get_vector_db
db = get_vector_db()
db.build_index()
```

### Database Errors

If database errors occur, reinitialize:

```bash
rm database/users.db  # Delete existing database
python -c "import sys; sys.path.insert(0, '.'); from database.init_db import init_database; init_database()"
```

### OpenAI API Errors

Make sure:
- Your API key is set in `.env` file
- You have sufficient API credits
- The model name is correct (gpt-4, gpt-4-turbo, or gpt-3.5-turbo)

## Features Overview

- ✅ Multi-agent AI system with LangGraph orchestration
- ✅ 500+ recipes with vector search
- ✅ 105+ meditation scripts
- ✅ 100+ yoga asanas
- ✅ Medical report parsing (PDF)
- ✅ Progress tracking with charts
- ✅ Achievement system
- ✅ SQLite database for data persistence

## Next Steps

1. Complete your profile
2. Generate your first fitness plan
3. Explore recipe recommendations
4. Start tracking your progress
5. Set up meditation and yoga routines

Enjoy your wellness journey with NutriAI Pro+! 🧘💪

