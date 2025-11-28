from typing import List, Dict, Tuple
import numpy as np
from database import DatabaseManager
from biobert_model import BioBERTModel

# added imports for softmax conversion
import torch
import torch.nn.functional as F

import math


class DiagnosisEngine:
    """Core diagnosis engine using BioBERT and rule-based logic"""

    def __init__(self, db_manager: DatabaseManager, biobert_model: BioBERTModel):
        self.db = db_manager
        self.biobert = biobert_model
        self.diseases_cache = None
        self.load_diseases()

    def load_diseases(self):
        """Load diseases knowledge base"""
        self.diseases_cache = self.db.get_all_diseases()
        print(
            f"Loaded {len(self.diseases_cache)} diseases from knowledge base")

    def analyze_symptoms(self, symptoms: List[str], vital_signs: Dict = None,
                         patient_data: Dict = None) -> Dict:
        """
        Main diagnosis function
        Returns differential diagnoses with confidence scores

        Minimal safe change:
        - collect raw adjusted scores
        - apply top-K softmax across them (with small temperature) so top confidences are meaningful
        - assign confidences back to diagnoses preserving order
        """
        if not self.diseases_cache:
            self.load_diseases()

        symptoms_text = ", ".join(symptoms).lower()

        diagnoses = []
        raw_scores = []  # collect adjusted_score values in the same order as diagnoses

        for disease in self.diseases_cache:
            disease_symptoms = ", ".join(disease['common_symptoms']).lower()

            # compute similarity between combined symptom text and disease description
            similarity_score = self.biobert.compute_similarity(
                symptoms_text, disease_symptoms)

            adjusted_score = self._apply_rules(
                similarity_score,
                symptoms,
                disease,
                vital_signs,
                patient_data
            )

            # keep candidates even if below display threshold; we'll filter after softmax if needed
            if adjusted_score > 0.0:
                matched = self._find_matched_symptoms(
                    symptoms, disease['common_symptoms'])
                diagnoses.append({
                    'disease': disease['disease_name'],
                    'raw_score': adjusted_score,            # store raw for later processing
                    'severity': disease['severity'],
                    'requires_specialist': disease['requires_specialist'],
                    'matched_symptoms': matched
                })
                raw_scores.append(adjusted_score)

        # If we have any candidate scores, compute confidences using top-K softmax
        # ---------- DEBUG + robust confidences block ----------
        if not raw_scores:
            diagnoses = []
        else:
            arr = np.array(raw_scores, dtype=float)

            # Debug prints — remove or comment out after testing
            print("DEBUG: raw_scores:", arr.tolist())
            print("DEBUG: min, max, mean, std:", float(arr.min()),
                  float(arr.max()), float(arr.mean()), float(arr.std()))

            std = float(arr.std())
            eps = 1e-6
            K = 5

            if std < 1e-4:
                # Very tiny variance -> use deterministic rank-based scoring
                top_weights = [0.40, 0.25, 0.15, 0.12, 0.08]
                idx_desc = np.argsort(-arr).tolist()
                confidences = [0.0] * len(arr)
                for rank, idx in enumerate(idx_desc[:K]):
                    w = top_weights[rank] if rank < len(top_weights) else 0.0
                    confidences[int(idx)] = round(w * 100.0, 1)
                for i, d in enumerate(diagnoses):
                    d['confidence'] = confidences[i]
                print("DEBUG: used rank-based fallback due to low std:", std)
            else:
                topk_idx = np.argsort(-arr)[:K].tolist()
                topk_scores = arr[topk_idx].astype(float)

                tmin = float(topk_scores.min())
                tmax = float(topk_scores.max())

                # Improved tie-break: when all top-K equal, create deterministic spread
                if math.isclose(tmax, tmin):
                    k = len(topk_scores)
                    # descending linear spacing from 1.0 to 0.6 (deterministic)
                    scaled = np.linspace(1.0, 0.6, num=k)
                else:
                    scaled = (topk_scores - tmin) / (tmax - tmin)

                # sharpen and softmax
                sharpen = 4.0
                logits = torch.tensor(scaled ** sharpen, dtype=torch.float32)

                temp = 0.2
                logits = logits / max(temp, 1e-6)
                probs = F.softmax(logits, dim=0).cpu().numpy()

                confidences = [0.0] * len(arr)
                for pos, p in zip(topk_idx, probs.tolist()):
                    confidences[int(pos)] = round(float(p * 100.0), 1)

                for i, d in enumerate(diagnoses):
                    d['confidence'] = confidences[i]

                print("DEBUG: used scaled+softmax path, std:",
                      std, "tmin,tmax:", tmin, tmax)
        # ---------- end block ----------

        # Sort by confidence (if present)
        diagnoses.sort(key=lambda x: x.get('confidence', 0.0), reverse=True)

        # Take top 5 differential diagnoses
        top_diagnoses = diagnoses[:5]

        # Determine if referral needed
        referral_needed, referral_reason = self._check_referral_criteria(
            top_diagnoses, vital_signs, patient_data)

        return {
            'differential_diagnoses': top_diagnoses,
            'referral_needed': referral_needed,
            'referral_reason': referral_reason
        }

    def _compute_confidences_softmax(self, scores: List[float], temperature: float = 0.2) -> List[float]:
        """
        Convert a list of raw scores (floats) into confidence percentages using softmax.
        temperature < 1.0 => more separation; >1.0 => smoother/more uniform.
        """
        try:
            t = float(temperature) if temperature is not None else 0.2
        except Exception:
            t = 0.2
        if t <= 0:
            t = 1e-6

        scores_tensor = torch.tensor(scores, dtype=torch.float32)
        logits = scores_tensor / t
        probs = F.softmax(logits, dim=0).cpu().numpy()  # shape (N,)
        confidences = (probs * 100.0).tolist()
        return confidences

    def _apply_rules(self, base_score: float, symptoms: List[str],
                     disease: Dict, vital_signs: Dict, patient_data: Dict) -> float:
        """
        Apply rule-based adjustments to BioBERT score.

        Changes:
        - Scale down raw base_score so pretrained embedding similarity doesn't dominate.
        - Keep boosts small.
        - Clamp to 0.99 (not 0.95) so we retain headroom.
        """
        # defensive cast
        try:
            score = float(base_score or 0.0)
        except Exception:
            score = 0.0

        # Scale down the embedding similarity to avoid saturating the score.
        EMB_SIM_SCALE = 0.6
        score = score * EMB_SIM_SCALE

        matched_count = len(self._find_matched_symptoms(
            symptoms, disease.get('common_symptoms', [])))
        total_disease_symptoms = max(
            1, len(disease.get('common_symptoms', [])))

        # Give proportional boost based on match percentage (small)
        match_ratio = matched_count / total_disease_symptoms
        symptom_boost = match_ratio * 0.12  # smaller boost than before
        score += symptom_boost

        if vital_signs:
            # High fever + fever-related diseases
            temp = vital_signs.get('temperature')
            if temp is not None:
                try:
                    tval = float(temp)
                except Exception:
                    tval = None
            else:
                tval = None

            if tval is not None and tval > 101:
                fever_terms = ['fever', 'malaria', 'dengue',
                               'typhoid', 'influenza', 'pneumonia']
                if any(term in disease.get('disease_name', '').lower() for term in fever_terms):
                    score += 0.05

            # Blood pressure abnormalities
            bp_systolic = vital_signs.get('bp_systolic')
            try:
                bp_val = float(
                    bp_systolic) if bp_systolic is not None else None
            except Exception:
                bp_val = None

            if bp_val is not None:
                if bp_val > 140 and 'hypertension' in disease.get('disease_name', '').lower():
                    score += 0.06
                elif bp_val < 90 and 'hypotension' in disease.get('disease_name', '').lower():
                    score += 0.06

            # Low oxygen saturation
            o2_sat = vital_signs.get('oxygen_saturation')
            try:
                o2_val = float(o2_sat) if o2_sat is not None else None
            except Exception:
                o2_val = None

            if o2_val is not None and o2_val < 95:
                respiratory_terms = [
                    'respiratory', 'pneumonia', 'asthma', 'copd', 'tuberculosis']
                if any(term in disease.get('disease_name', '').lower() for term in respiratory_terms):
                    score += 0.05

        if patient_data:
            try:
                age = float(patient_data.get('age', 0))
            except Exception:
                age = 0

            # Pediatric diseases
            if age < 12:
                pediatric_terms = ['measles', 'chickenpox', 'mumps', 'croup']
                if any(term in disease.get('disease_name', '').lower() for term in pediatric_terms):
                    score += 0.03

            # Geriatric conditions
            if age > 60:
                geriatric_terms = ['arthritis', 'diabetes',
                                   'hypertension', 'osteoporosis']
                if any(term in disease.get('disease_name', '').lower() for term in geriatric_terms):
                    score += 0.03

        # final clamp: keep under 0.99 so we don't saturate
        return max(0.0, min(0.99, score))

    def _find_matched_symptoms(self, patient_symptoms: List[str],
                               disease_symptoms: List[str]) -> List[str]:
        """Find overlapping symptoms"""
        matched = []
        patient_symptoms_lower = [s.lower() for s in patient_symptoms]

        for disease_symptom in disease_symptoms:
            for patient_symptom in patient_symptoms_lower:
                if disease_symptom.lower() in patient_symptom or patient_symptom in disease_symptom.lower():
                    matched.append(disease_symptom)
                    break

        return matched

    def _check_referral_criteria(self, diagnoses: List[Dict],
                                 vital_signs: Dict, patient_data: Dict) -> Tuple[bool, str]:
        """Determine if specialist referral is needed"""
        reasons = []

        # Check top diagnosis
        if diagnoses and diagnoses[0]['requires_specialist']:
            reasons.append(
                f"Suspected {diagnoses[0]['disease']} requires specialist consultation")

        # Critical vital signs
        if vital_signs:
            if vital_signs.get('temperature', 0) > 103:
                reasons.append("Very high fever (>103°F)")

            if vital_signs.get('bp_systolic', 120) > 180:
                reasons.append("Severely elevated blood pressure")

            if vital_signs.get('oxygen_saturation', 100) < 90:
                reasons.append("Low oxygen saturation (<90%)")

            if vital_signs.get('heart_rate', 80) > 120 or vital_signs.get('heart_rate', 80) < 50:
                reasons.append("Abnormal heart rate")

        # Low confidence in diagnosis
        if diagnoses and diagnoses[0].get('confidence', 0) < 50:
            reasons.append(
                "Uncertain diagnosis - requires further investigation")

        # Multiple high-severity conditions
        high_severity_count = sum(1 for d in diagnoses[:3] if d.get(
            'severity') in ['High', 'Critical'])
        if high_severity_count >= 2:
            reasons.append("Multiple high-severity conditions suspected")

        return len(reasons) > 0, "; ".join(reasons)

    def get_treatment_protocol(self, disease_name: str, patient_data: Dict) -> Dict:
        """Get treatment recommendations for diagnosed disease"""
        disease = next(
            (d for d in self.diseases_cache if d['disease_name'] == disease_name), None)

        if not disease:
            return {'error': 'Disease not found in knowledge base'}

        treatment = disease['treatment_protocol'].copy()

        # Adjust dosages based on patient demographics
        if patient_data:
            age = patient_data.get('age', 0)
            weight = patient_data.get('weight', 0)

            if 'medications' in treatment:
                for med in treatment['medications']:
                    if age < 12:
                        med['dosage_note'] = "Use pediatric formulation. Consult dosage chart."
                    elif weight and weight < 45:
                        med['dosage_note'] = "Consider reduced dosage for low body weight."

        # Increment disease occurrence count
        self.db.increment_disease_count(disease_name)

        return treatment

    def check_drug_interactions(self, drugs: List[str], patient_data: Dict) -> Dict:
        """Check for drug interactions and contraindications"""
        interactions = []
        contraindications = []

        # Get drug information
        drug_details = []
        for drug_name in drugs:
            drug_info = self.db.get_drug(drug_name)
            if drug_info:
                drug_details.append(drug_info)

        # Check pairwise interactions
        for i, drug1 in enumerate(drug_details):
            for drug2 in drug_details[i+1:]:
                if drug2['drug_name'] in drug1['interactions']:
                    interactions.append({
                        'drug1': drug1['drug_name'],
                        'drug2': drug2['drug_name'],
                        'severity': 'Moderate',
                        'note': 'Known interaction - monitor patient'
                    })

        # Check patient-specific contraindications
        if patient_data:
            allergies = patient_data.get('allergies', [])
            chronic_conditions = patient_data.get('chronic_conditions', [])

            for drug in drug_details:
                # Allergy check
                for allergy in allergies:
                    if allergy.lower() in drug['drug_name'].lower() or allergy.lower() in drug['generic_name'].lower():
                        contraindications.append({
                            'drug': drug['drug_name'],
                            'reason': f'Patient allergic to {allergy}',
                            'severity': 'High'
                        })

                # Pregnancy/lactation check
                if patient_data.get('gender') == 'Female':
                    if patient_data.get('pregnant') and not drug['pregnancy_safe']:
                        contraindications.append({
                            'drug': drug['drug_name'],
                            'reason': 'Not safe during pregnancy',
                            'severity': 'High'
                        })

                    if patient_data.get('lactating') and not drug['lactation_safe']:
                        contraindications.append({
                            'drug': drug['drug_name'],
                            'reason': 'Not safe during lactation',
                            'severity': 'Moderate'
                        })

        return {
            'interactions': interactions,
            'contraindications': contraindications,
            'safe_to_prescribe': len(contraindications) == 0
        }
