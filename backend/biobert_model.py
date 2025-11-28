from transformers import AutoTokenizer, AutoModel
import torch
import numpy as np
from typing import List, Dict
import os

class BioBERTModel:
    """BioBERT model wrapper for medical text analysis"""
    
    def __init__(self, model_name: str = "dmis-lab/biobert-v1.1"):
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        print(f"Loading BioBERT model on {self.device}...")
        
        # Load BioBERT model and tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name).to(self.device)
        self.model.eval()
        
        print("BioBERT model loaded successfully!")
    
    def encode_text(self, text: str) -> np.ndarray:
        """Encode text into embeddings using BioBERT"""
        inputs = self.tokenizer(text, return_tensors="pt", padding=True, 
                               truncation=True, max_length=512).to(self.device)
        
        with torch.no_grad():
            outputs = self.model(**inputs)
            # Use CLS token embedding as sentence representation
            embeddings = outputs.last_hidden_state[:, 0, :].cpu().numpy()
        
        return embeddings
    
    def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute cosine similarity between two texts"""
        emb1 = self.encode_text(text1)
        emb2 = self.encode_text(text2)
        
        # Cosine similarity
        similarity = np.dot(emb1, emb2.T) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        return float(similarity[0][0])
    
    def batch_similarity(self, query: str, candidates: List[str]) -> List[float]:
        """Compute similarity between query and multiple candidates"""
        query_emb = self.encode_text(query)
        similarities = []
        
        for candidate in candidates:
            candidate_emb = self.encode_text(candidate)
            similarity = np.dot(query_emb, candidate_emb.T) / (
                np.linalg.norm(query_emb) * np.linalg.norm(candidate_emb)
            )
            similarities.append(float(similarity[0][0]))
        
        return similarities
