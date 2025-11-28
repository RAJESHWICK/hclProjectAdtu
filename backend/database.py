import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import json
from contextlib import contextmanager

class DatabaseManager:
    def __init__(self, db_path: str = "medical_assistant.db"):
        self.db_path = db_path
        self.init_database()
    
    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def init_database(self):
        """Initialize all database tables"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Patients table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    gender TEXT NOT NULL,
                    weight REAL,
                    height REAL,
                    blood_group TEXT,
                    allergies TEXT,
                    chronic_conditions TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Consultations table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS consultations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT NOT NULL,
                    symptoms TEXT NOT NULL,
                    vital_signs TEXT,
                    medical_history TEXT,
                    diagnosis_result TEXT,
                    confidence_scores TEXT,
                    treatment_protocol TEXT,
                    referral_needed BOOLEAN DEFAULT 0,
                    referral_reason TEXT,
                    healthcare_worker TEXT,
                    consultation_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (patient_id) REFERENCES patients(patient_id)
                )
            """)
            
            # Diseases knowledge base
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS diseases (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    disease_name TEXT UNIQUE NOT NULL,
                    disease_name_hindi TEXT,
                    disease_name_tamil TEXT,
                    disease_name_telugu TEXT,
                    disease_name_bengali TEXT,
                    common_symptoms TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    treatment_protocol TEXT NOT NULL,
                    requires_specialist BOOLEAN DEFAULT 0,
                    occurrence_count INTEGER DEFAULT 0,
                    description TEXT
                )
            """)
            
            # Drugs database
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS drugs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    drug_name TEXT UNIQUE NOT NULL,
                    generic_name TEXT,
                    drug_category TEXT,
                    interactions TEXT,
                    contraindications TEXT,
                    adult_dosage TEXT,
                    child_dosage TEXT,
                    pregnancy_safe BOOLEAN,
                    lactation_safe BOOLEAN
                )
            """)
            
            # Symptoms mapping
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS symptoms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symptom_name TEXT UNIQUE NOT NULL,
                    symptom_name_hindi TEXT,
                    symptom_name_tamil TEXT,
                    symptom_name_telugu TEXT,
                    symptom_name_bengali TEXT,
                    related_diseases TEXT
                )
            """)
            
            conn.commit()
    
    def add_patient(self, patient_data: Dict) -> str:
        """Add a new patient record"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO patients (patient_id, name, age, gender, weight, height, 
                                    blood_group, allergies, chronic_conditions)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                patient_data['patient_id'],
                patient_data['name'],
                patient_data['age'],
                patient_data['gender'],
                patient_data.get('weight'),
                patient_data.get('height'),
                patient_data.get('blood_group'),
                json.dumps(patient_data.get('allergies', [])),
                json.dumps(patient_data.get('chronic_conditions', []))
            ))
            return patient_data['patient_id']
    
    def get_patient(self, patient_id: str) -> Optional[Dict]:
        """Retrieve patient information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM patients WHERE patient_id = ?", (patient_id,))
            row = cursor.fetchone()
            if row:
                patient = dict(row)
                patient['allergies'] = json.loads(patient['allergies']) if patient['allergies'] else []
                patient['chronic_conditions'] = json.loads(patient['chronic_conditions']) if patient['chronic_conditions'] else []
                return patient
            return None
    
    def add_consultation(self, consultation_data: Dict) -> int:
        """Record a new consultation"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO consultations (patient_id, symptoms, vital_signs, medical_history,
                                         diagnosis_result, confidence_scores, treatment_protocol,
                                         referral_needed, referral_reason, healthcare_worker)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                consultation_data['patient_id'],
                json.dumps(consultation_data['symptoms']),
                json.dumps(consultation_data.get('vital_signs', {})),
                json.dumps(consultation_data.get('medical_history', [])),
                json.dumps(consultation_data.get('diagnosis_result', [])),
                json.dumps(consultation_data.get('confidence_scores', {})),
                json.dumps(consultation_data.get('treatment_protocol', {})),
                consultation_data.get('referral_needed', False),
                consultation_data.get('referral_reason', ''),
                consultation_data.get('healthcare_worker', '')
            ))
            return cursor.lastrowid
    
    def add_disease(self, disease_data: Dict):
        """Add or update disease information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO diseases 
                (disease_name, disease_name_hindi, disease_name_tamil, disease_name_telugu,
                 disease_name_bengali, common_symptoms, severity, treatment_protocol,
                 requires_specialist, description)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                disease_data['disease_name'],
                disease_data.get('disease_name_hindi', ''),
                disease_data.get('disease_name_tamil', ''),
                disease_data.get('disease_name_telugu', ''),
                disease_data.get('disease_name_bengali', ''),
                json.dumps(disease_data['common_symptoms']),
                disease_data['severity'],
                json.dumps(disease_data['treatment_protocol']),
                disease_data.get('requires_specialist', False),
                disease_data.get('description', '')
            ))
    
    def get_all_diseases(self) -> List[Dict]:
        """Get all diseases from knowledge base"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM diseases")
            rows = cursor.fetchall()
            diseases = []
            for row in rows:
                disease = dict(row)
                disease['common_symptoms'] = json.loads(disease['common_symptoms'])
                disease['treatment_protocol'] = json.loads(disease['treatment_protocol'])
                diseases.append(disease)
            return diseases
    
    def increment_disease_count(self, disease_name: str):
        """Increment occurrence count for a disease"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE diseases 
                SET occurrence_count = occurrence_count + 1 
                WHERE disease_name = ?
            """, (disease_name,))
    
    def add_drug(self, drug_data: Dict):
        """Add drug information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO drugs 
                (drug_name, generic_name, drug_category, interactions, contraindications,
                 adult_dosage, child_dosage, pregnancy_safe, lactation_safe)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                drug_data['drug_name'],
                drug_data.get('generic_name', ''),
                drug_data.get('drug_category', ''),
                json.dumps(drug_data.get('interactions', [])),
                json.dumps(drug_data.get('contraindications', [])),
                drug_data.get('adult_dosage', ''),
                drug_data.get('child_dosage', ''),
                drug_data.get('pregnancy_safe', True),
                drug_data.get('lactation_safe', True)
            ))
    
    def get_drug(self, drug_name: str) -> Optional[Dict]:
        """Get drug information"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM drugs WHERE drug_name = ?", (drug_name,))
            row = cursor.fetchone()
            if row:
                drug = dict(row)
                drug['interactions'] = json.loads(drug['interactions']) if drug['interactions'] else []
                drug['contraindications'] = json.loads(drug['contraindications']) if drug['contraindications'] else []
                return drug
            return None
    
    def add_symptom(self, symptom_data: Dict):
        """Add symptom mapping"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO symptoms 
                (symptom_name, symptom_name_hindi, symptom_name_tamil, 
                 symptom_name_telugu, symptom_name_bengali, related_diseases)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                symptom_data['symptom_name'],
                symptom_data.get('symptom_name_hindi', ''),
                symptom_data.get('symptom_name_tamil', ''),
                symptom_data.get('symptom_name_telugu', ''),
                symptom_data.get('symptom_name_bengali', ''),
                json.dumps(symptom_data.get('related_diseases', []))
            ))
