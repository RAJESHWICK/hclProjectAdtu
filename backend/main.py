from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import uuid

from database import DatabaseManager
from biobert_model import BioBERTModel
from diagnosis_engine import DiagnosisEngine
from seed_data import seed_database
from translation import translator
from offline_cache import offline_cache

app = FastAPI(title="Medical Diagnosis Assistant API")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
db_manager = DatabaseManager()
biobert_model = None
diagnosis_engine = None

# Pydantic models for API
class PatientCreate(BaseModel):
    name: str
    age: int
    gender: str
    weight: Optional[float] = None
    height: Optional[float] = None
    blood_group: Optional[str] = None
    allergies: Optional[List[str]] = []
    chronic_conditions: Optional[List[str]] = []

class VitalSigns(BaseModel):
    temperature: Optional[float] = None
    bp_systolic: Optional[int] = None
    bp_diastolic: Optional[int] = None
    heart_rate: Optional[int] = None
    respiratory_rate: Optional[int] = None
    oxygen_saturation: Optional[float] = None

class DiagnosisRequest(BaseModel):
    patient_id: str
    symptoms: List[str]
    vital_signs: Optional[VitalSigns] = None
    medical_history: Optional[List[str]] = []
    healthcare_worker: Optional[str] = ""
    language: Optional[str] = "english"

class DrugInteractionCheck(BaseModel):
    patient_id: str
    drugs: List[str]

def update_offline_cache():
    """Update offline cache with latest data"""
    try:
        diseases = db_manager.get_all_diseases()
        offline_cache.save_diseases(diseases)
        print("Offline cache updated successfully")
    except Exception as e:
        print(f"Error updating offline cache: {e}")

@app.on_event("startup")
async def startup_event():
    """Initialize BioBERT model on startup"""
    global biobert_model, diagnosis_engine
    
    print("Initializing Medical Diagnosis Assistant...")
    
    # Seed database with sample data
    seed_database(db_manager)
    
    # Load BioBERT model
    biobert_model = BioBERTModel()
    
    # Initialize diagnosis engine
    diagnosis_engine = DiagnosisEngine(db_manager, biobert_model)
    
    update_offline_cache()
    
    print("System ready!")

@app.get("/")
async def root():
    return {
        "message": "Medical Diagnosis Assistant API",
        "version": "1.0.0",
        "status": "online"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "model_loaded": biobert_model is not None,
        "engine_ready": diagnosis_engine is not None
    }

@app.post("/patients")
async def create_patient(patient: PatientCreate):
    """Register a new patient"""
    try:
        patient_id = f"PAT{datetime.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"
        patient_data = patient.dict()
        patient_data['patient_id'] = patient_id
        
        db_manager.add_patient(patient_data)
        
        return {
            "success": True,
            "patient_id": patient_id,
            "message": "Patient registered successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patients/{patient_id}")
async def get_patient(patient_id: str):
    """Get patient information"""
    patient = db_manager.get_patient(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@app.post("/diagnose")
async def diagnose(request: DiagnosisRequest):
    """
    Main diagnosis endpoint
    Analyzes symptoms and returns differential diagnoses
    """
    if not diagnosis_engine:
        raise HTTPException(status_code=503, detail="Diagnosis engine not initialized")
    
    try:
        # Get patient data
        patient_data = db_manager.get_patient(request.patient_id)
        if not patient_data:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        print(f"[v0] Processing diagnosis for patient {request.patient_id}")
        print(f"[v0] Symptoms: {request.symptoms}")
        
        # Convert vital signs to dict
        vital_signs_dict = request.vital_signs.dict() if request.vital_signs else {}
        
        # Run diagnosis
        diagnosis_result = diagnosis_engine.analyze_symptoms(
            symptoms=request.symptoms,
            vital_signs=vital_signs_dict,
            patient_data=patient_data
        )
        
        print(f"[v0] Top diagnoses:")
        for diag in diagnosis_result['differential_diagnoses'][:3]:
            print(f"  - {diag['disease']}: {diag['confidence']}%")
        
        # Get treatment protocols for top diagnosis
        if diagnosis_result['differential_diagnoses']:
            top_disease = diagnosis_result['differential_diagnoses'][0]['disease']
            treatment = diagnosis_engine.get_treatment_protocol(top_disease, patient_data)
            diagnosis_result['recommended_treatment'] = treatment
        
        if request.language and request.language.lower() != 'english':
            diagnosis_result = translator.translate_diagnosis_result(
                diagnosis_result, 
                request.language
            )
        
        # Save consultation record
        consultation_data = {
            'patient_id': request.patient_id,
            'symptoms': request.symptoms,
            'vital_signs': vital_signs_dict,
            'medical_history': request.medical_history,
            'diagnosis_result': diagnosis_result['differential_diagnoses'],
            'confidence_scores': {d['disease']: d['confidence'] for d in diagnosis_result['differential_diagnoses']},
            'treatment_protocol': diagnosis_result.get('recommended_treatment', {}),
            'referral_needed': diagnosis_result['referral_needed'],
            'referral_reason': diagnosis_result['referral_reason'],
            'healthcare_worker': request.healthcare_worker
        }
        
        consultation_id = db_manager.add_consultation(consultation_data)
        diagnosis_result['consultation_id'] = consultation_id
        
        return diagnosis_result
    
    except Exception as e:
        print(f"[v0] Diagnosis error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/drug-interactions")
async def check_drug_interactions(request: DrugInteractionCheck):
    """Check for drug interactions and contraindications"""
    if not diagnosis_engine:
        raise HTTPException(status_code=503, detail="Diagnosis engine not initialized")
    
    try:
        patient_data = db_manager.get_patient(request.patient_id)
        if not patient_data:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        result = diagnosis_engine.check_drug_interactions(request.drugs, patient_data)
        return result
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/diseases")
async def get_diseases():
    """Get all diseases in knowledge base"""
    try:
        diseases = db_manager.get_all_diseases()
        return {"diseases": diseases, "count": len(diseases)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/statistics")
async def get_statistics():
    """Get system statistics"""
    try:
        diseases = db_manager.get_all_diseases()
        
        # Calculate statistics
        total_diseases = len(diseases)
        total_occurrences = sum(d['occurrence_count'] for d in diseases)
        
        # Top 10 most common diseases
        top_diseases = sorted(diseases, key=lambda x: x['occurrence_count'], reverse=True)[:10]
        
        return {
            "total_diseases": total_diseases,
            "total_consultations": total_occurrences,
            "top_diseases": [
                {"name": d['disease_name'], "count": d['occurrence_count']} 
                for d in top_diseases
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/offline/cache-info")
async def get_cache_info():
    """Get information about offline cache"""
    return {
        "cache_available": offline_cache.is_cache_available(),
        "cache_info": offline_cache.get_cache_info()
    }

@app.post("/offline/update-cache")
async def update_cache(background_tasks: BackgroundTasks):
    """Manually trigger cache update"""
    background_tasks.add_task(update_offline_cache)
    return {"message": "Cache update initiated"}

@app.get("/translate/{key}/{language}")
async def translate_term(key: str, language: str):
    """Translate a medical term"""
    return {
        "key": key,
        "language": language,
        "translation": translator.translate(key, language)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
