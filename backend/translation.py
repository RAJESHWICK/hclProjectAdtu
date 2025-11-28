"""
Multilingual translation module
Supports Hindi, Tamil, Assamese, Bengali, and English
"""

from typing import Dict

class Translator:
    """Simple translation dictionary for medical terms"""
    
    def __init__(self):
        self.translations = {
            # UI Labels
            'patient_registration': {
                'english': 'Patient Registration',
                'hindi': 'रोगी पंजीकरण',
                'tamil': 'நோயாளி பதிவு',
                'assamese': 'ৰোগী পঞ্জীয়ন',
                'bengali': 'রোগীর নিবন্ধন'
            },
            'diagnosis': {
                'english': 'Diagnosis',
                'hindi': 'निदान',
                'tamil': 'நோய் கண்டறிதல்',
                'assamese': 'নিদান',
                'bengali': 'রোগ নির্ণয়'
            },
            'symptoms': {
                'english': 'Symptoms',
                'hindi': 'लक्षण',
                'tamil': 'அறிகுறிகள்',
                'assamese': 'লক্ষণ',
                'bengali': 'লক্ষণ'
            },
            'treatment': {
                'english': 'Treatment',
                'hindi': 'उपचार',
                'tamil': 'சிகிச்சை',
                'assamese': 'চিকিৎসা',
                'bengali': 'চিকিৎসা'
            },
            'medications': {
                'english': 'Medications',
                'hindi': 'दवाइयाँ',
                'tamil': 'மருந்துகள்',
                'assamese': 'ঔষধ',
                'bengali': 'ওষুধ'
            },
            'referral_needed': {
                'english': 'Specialist Referral Required',
                'hindi': 'विशेषज्ञ रेफरल आवश्यक',
                'tamil': 'நிபுணர் பரிந்துரை தேவை',
                'assamese': 'বিশেষজ্ঞ ৰেফাৰেল প্ৰয়োজন',
                'bengali': 'বিশেষজ্ঞের রেফারেল প্রয়োজন'
            },
            'high_severity': {
                'english': 'High Severity',
                'hindi': 'उच्च गंभीरता',
                'tamil': 'அதிக தீவிரம்',
                'assamese': 'উচ্চ গুৰুত্ব',
                'bengali': 'উচ্চ তীব্রতা'
            },
            'moderate_severity': {
                'english': 'Moderate Severity',
                'hindi': 'मध्यम गंभीरता',
                'tamil': 'மிதமான தீவிரம்',
                'assamese': 'মধ্যম গুৰুত্ব',
                'bengali': 'মাঝারি তীব্রতা'
            },
            'low_severity': {
                'english': 'Low Severity',
                'hindi': 'कम गंभीरता',
                'tamil': 'குறைவான தீவிரம்',
                'assamese': 'নিম্ন গুৰুত্ব',
                'bengali': 'কম তীব্রতা'
            },
            'dosage': {
                'english': 'Dosage',
                'hindi': 'खुराक',
                'tamil': 'அளவு',
                'assamese': 'ডোজ',
                'bengali': 'ডোজ'
            },
            'frequency': {
                'english': 'Frequency',
                'hindi': 'आवृत्ति',
                'tamil': 'அதிர்வெண்',
                'assamese': 'পুনৰাবৃত্তি',
                'bengali': 'ফ্রিকোয়েন্সি'
            },
            'duration': {
                'english': 'Duration',
                'hindi': 'अवधि',
                'tamil': 'காலம்',
                'assamese': 'সময়কাল',
                'bengali': 'সময়কাল'
            }
        }
    
    def translate(self, key: str, language: str = 'english') -> str:
        """Translate a key to specified language"""
        language = language.lower()
        if key in self.translations and language in self.translations[key]:
            return self.translations[key][language]
        return key
    
    def get_disease_name(self, disease_data: Dict, language: str = 'english') -> str:
        """Get disease name in specified language"""
        language = language.lower()
        
        if language == 'hindi' and disease_data.get('disease_name_hindi'):
            return disease_data['disease_name_hindi']
        elif language == 'tamil' and disease_data.get('disease_name_tamil'):
            return disease_data['disease_name_tamil']
        elif language == 'assamese' and disease_data.get('disease_name_assamese'):
            return disease_data['disease_name_assamese']
        elif language == 'bengali' and disease_data.get('disease_name_bengali'):
            return disease_data['disease_name_bengali']
        
        return disease_data.get('disease_name', '')
    
    def translate_diagnosis_result(self, result: Dict, language: str = 'english') -> Dict:
        """Translate diagnosis result to specified language"""
        if language == 'english':
            return result
        
        translated = result.copy()
        
        # Translate diagnosis labels
        if 'differential_diagnoses' in translated:
            for diagnosis in translated['differential_diagnoses']:
                # Keep disease name as is (already has translations in DB)
                if 'severity' in diagnosis:
                    severity_key = f"{diagnosis['severity'].lower()}_severity"
                    diagnosis['severity_translated'] = self.translate(severity_key, language)
        
        # Translate common terms
        translated['labels'] = {
            'symptoms': self.translate('symptoms', language),
            'treatment': self.translate('treatment', language),
            'medications': self.translate('medications', language),
            'dosage': self.translate('dosage', language),
            'frequency': self.translate('frequency', language),
            'duration': self.translate('duration', language)
        }
        
        return translated

# Global translator instance
translator = Translator()
