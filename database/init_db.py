"""Initialize SQLite database with required tables"""
import sqlite3
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from config import DATABASE_PATH
except ImportError:
    # Fallback if config not available
    DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "database", "users.db")

def init_database():
    """Create database and all required tables"""
    # Create database directory if it doesn't exist
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Table: users
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            height_cm REAL NOT NULL,
            weight_kg REAL NOT NULL,
            activity_level TEXT NOT NULL,
            fitness_goal TEXT NOT NULL,
            fitness_level TEXT NOT NULL,
            equipment TEXT,
            time_available INTEGER,
            physical_limitations TEXT,
            dietary_restrictions TEXT,
            cuisine_preferences TEXT,
            cooking_skill TEXT,
            allergies TEXT,
            meditation_experience TEXT,
            yoga_experience TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Table: daily_plans
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_plans (
            plan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date DATE NOT NULL,
            calorie_target INTEGER,
            protein_target INTEGER,
            carbs_target INTEGER,
            fats_target INTEGER,
            workout_plan TEXT,
            meal_plan TEXT,
            meditation_session TEXT,
            yoga_sequence TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Table: progress_logs
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS progress_logs (
            log_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date DATE NOT NULL,
            weight_kg REAL,
            calories_consumed INTEGER,
            protein_consumed INTEGER,
            carbs_consumed INTEGER,
            fats_consumed INTEGER,
            workout_completed BOOLEAN DEFAULT 0,
            meditation_completed BOOLEAN DEFAULT 0,
            yoga_completed BOOLEAN DEFAULT 0,
            mood TEXT,
            stress_level INTEGER,
            energy_level INTEGER,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Table: medical_reports
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medical_reports (
            report_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            upload_date DATE NOT NULL,
            report_data TEXT,
            file_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    # Table: achievements
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS achievements (
            achievement_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            badge_name TEXT NOT NULL,
            earned_date DATE NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    
    conn.commit()
    conn.close()
    print(f"Database initialized at {DATABASE_PATH}")

if __name__ == "__main__":
    init_database()

