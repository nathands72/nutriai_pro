"""Embedding utilities for vector search"""
from sentence_transformers import SentenceTransformer
import os
from config import EMBEDDING_MODEL

# Global model instance (loaded once)
_model = None

def get_embedding_model():
    """Get or initialize the embedding model"""
    global _model
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    return _model

def generate_embeddings(texts: list) -> list:
    """
    Generate embeddings for a list of texts
    
    Args:
        texts: List of text strings
    
    Returns:
        List of embedding vectors
    """
    model = get_embedding_model()
    embeddings = model.encode(texts, show_progress_bar=False)
    return embeddings.tolist()

