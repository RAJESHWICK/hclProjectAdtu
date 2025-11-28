"""
Offline caching mechanism for low-connectivity environments
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional

class OfflineCache:
    """Manage offline data cache for diagnosis system"""
    
    def __init__(self, cache_dir: str = "offline_cache"):
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        
        self.disease_cache_file = os.path.join(cache_dir, "diseases.json")
        self.drug_cache_file = os.path.join(cache_dir, "drugs.json")
        self.symptom_cache_file = os.path.join(cache_dir, "symptoms.json")
        self.metadata_file = os.path.join(cache_dir, "metadata.json")
    
    def save_diseases(self, diseases: List[Dict]):
        """Cache diseases data for offline use"""
        with open(self.disease_cache_file, 'w', encoding='utf-8') as f:
            json.dump(diseases, f, ensure_ascii=False, indent=2)
        self._update_metadata('diseases', len(diseases))
    
    def load_diseases(self) -> Optional[List[Dict]]:
        """Load diseases from cache"""
        try:
            if os.path.exists(self.disease_cache_file):
                with open(self.disease_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading diseases cache: {e}")
        return None
    
    def save_drugs(self, drugs: List[Dict]):
        """Cache drugs data for offline use"""
        with open(self.drug_cache_file, 'w', encoding='utf-8') as f:
            json.dump(drugs, f, ensure_ascii=False, indent=2)
        self._update_metadata('drugs', len(drugs))
    
    def load_drugs(self) -> Optional[List[Dict]]:
        """Load drugs from cache"""
        try:
            if os.path.exists(self.drug_cache_file):
                with open(self.drug_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading drugs cache: {e}")
        return None
    
    def save_symptoms(self, symptoms: List[Dict]):
        """Cache symptoms data for offline use"""
        with open(self.symptom_cache_file, 'w', encoding='utf-8') as f:
            json.dump(symptoms, f, ensure_ascii=False, indent=2)
        self._update_metadata('symptoms', len(symptoms))
    
    def load_symptoms(self) -> Optional[List[Dict]]:
        """Load symptoms from cache"""
        try:
            if os.path.exists(self.symptom_cache_file):
                with open(self.symptom_cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Error loading symptoms cache: {e}")
        return None
    
    def _update_metadata(self, data_type: str, count: int):
        """Update cache metadata"""
        metadata = {}
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r') as f:
                metadata = json.load(f)
        
        metadata[data_type] = {
            'count': count,
            'last_updated': datetime.now().isoformat()
        }
        
        with open(self.metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def get_cache_info(self) -> Dict:
        """Get information about cached data"""
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {}
    
    def is_cache_available(self) -> bool:
        """Check if offline cache is available"""
        return (os.path.exists(self.disease_cache_file) and 
                os.path.exists(self.drug_cache_file))

# Global cache instance
offline_cache = OfflineCache()
