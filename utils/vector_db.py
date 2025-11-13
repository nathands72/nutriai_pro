"""FAISS vector database operations for recipe search"""
import faiss
import numpy as np
import json
import os
from typing import List, Dict, Optional
from utils.embeddings import generate_embeddings
from config import RECIPES_FILE, FAISS_INDEX_PATH, DATA_DIR


class RecipeVectorDB:
    """FAISS-based vector database for recipe search"""
    
    def __init__(self):
        self.index = None
        self.recipes = []
        self.recipe_embeddings = []
        self.dimension = 384  # all-MiniLM-L6-v2 dimension
        
    def load_recipes(self):
        """Load recipes from JSON file"""
        if not os.path.exists(RECIPES_FILE):
            return []
        
        with open(RECIPES_FILE, 'r', encoding='utf-8') as f:
            self.recipes = json.load(f)
        return self.recipes
    
    def build_index(self, force_rebuild: bool = False):
        """Build FAISS index from recipes"""
        if not force_rebuild and os.path.exists(FAISS_INDEX_PATH):
            self.load_index()
            return
        
        self.load_recipes()
        if not self.recipes:
            print("No recipes found to index")
            return
        
        # Create recipe text for embedding (ingredients + name)
        recipe_texts = []
        for recipe in self.recipes:
            ingredients_text = ", ".join(recipe.get("ingredients", []))
            recipe_text = f"{recipe.get('name', '')} {ingredients_text} {recipe.get('cuisine', '')}"
            recipe_texts.append(recipe_text)
        
        # Generate embeddings
        print("Generating embeddings for recipes...")
        self.recipe_embeddings = generate_embeddings(recipe_texts)
        
        # Create FAISS index
        self.index = faiss.IndexFlatL2(self.dimension)
        embeddings_array = np.array(self.recipe_embeddings).astype('float32')
        self.index.add(embeddings_array)
        
        # Save index
        os.makedirs(DATA_DIR, exist_ok=True)
        faiss.write_index(self.index, FAISS_INDEX_PATH)
        print(f"Index built and saved with {len(self.recipes)} recipes")
    
    def load_index(self):
        """Load existing FAISS index"""
        if not os.path.exists(FAISS_INDEX_PATH):
            return False
        
        self.index = faiss.read_index(FAISS_INDEX_PATH)
        self.load_recipes()
        
        # Regenerate embeddings for search
        recipe_texts = []
        for recipe in self.recipes:
            ingredients_text = ", ".join(recipe.get("ingredients", []))
            recipe_text = f"{recipe.get('name', '')} {ingredients_text} {recipe.get('cuisine', '')}"
            recipe_texts.append(recipe_text)
        
        self.recipe_embeddings = generate_embeddings(recipe_texts)
        return True
    
    def search(
        self,
        query: str,
        k: int = 10,
        dietary_restrictions: Optional[List[str]] = None,
        max_calories: Optional[int] = None,
        min_protein: Optional[int] = None
    ) -> List[Dict]:
        """
        Search recipes by query with filters
        
        Args:
            query: Search query string
            k: Number of results to return
            dietary_restrictions: List of dietary restrictions to filter
            max_calories: Maximum calories per serving
            min_protein: Minimum protein per serving
        
        Returns:
            List of matching recipes
        """
        if self.index is None:
            if not self.load_index():
                self.build_index()
        
        # Generate query embedding
        query_embedding = generate_embeddings([query])[0]
        query_vector = np.array([query_embedding]).astype('float32')
        
        # Search
        distances, indices = self.index.search(query_vector, min(k * 3, len(self.recipes)))
        
        # Filter results
        results = []
        for idx in indices[0]:
            if idx >= len(self.recipes):
                continue
            
            recipe = self.recipes[idx].copy()
            
            # Apply filters
            if dietary_restrictions:
                recipe_tags = recipe.get("dietary_tags", [])
                if not any(tag.lower() in [r.lower() for r in dietary_restrictions] for tag in recipe_tags):
                    # Check if recipe matches at least one restriction
                    continue
            
            if max_calories:
                calories = recipe.get("nutrition", {}).get("calories", 0)
                if calories > max_calories:
                    continue
            
            if min_protein:
                protein = recipe.get("nutrition", {}).get("protein_g", 0)
                if protein < min_protein:
                    continue
            
            results.append(recipe)
            if len(results) >= k:
                break
        
        return results


# Global instance
_vector_db = None

def get_vector_db() -> RecipeVectorDB:
    """Get or initialize vector database instance"""
    global _vector_db
    if _vector_db is None:
        _vector_db = RecipeVectorDB()
        _vector_db.load_recipes()
        if not _vector_db.load_index():
            _vector_db.build_index()
    return _vector_db

