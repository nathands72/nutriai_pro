"""Configuration settings for NutriAI Pro+"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4")

# Database Configuration
DATABASE_PATH = "database/users.db"

# Data Paths
DATA_DIR = "data"
RECIPES_FILE = os.path.join(DATA_DIR, "recipes.json")
MEDITATIONS_FILE = os.path.join(DATA_DIR, "meditations.json")
YOGA_ASANAS_FILE = os.path.join(DATA_DIR, "yoga_asanas.json")

# FAISS Configuration
FAISS_INDEX_PATH = os.path.join(DATA_DIR, "recipes_faiss.index")
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Application Settings
APP_NAME = "NutriAI Pro+"
APP_VERSION = "1.0.0"

