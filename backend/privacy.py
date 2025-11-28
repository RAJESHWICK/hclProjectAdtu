"""
Patient Privacy and Data Protection Module
Implements anonymization and data protection features
"""

import hashlib
import secrets
from typing import Dict, Optional
from datetime import datetime, timedelta

class PrivacyManager:
    """Manage patient data privacy and anonymization"""
    
    def __init__(self):
        self.anonymization_key = secrets.token_hex(32)
    
    def anonymize_patient_id(self, patient_id: str) -> str:
        """Create anonymized hash of patient ID for reporting"""
        return hashlib.sha256(f"{patient_id}{self.anonymization_key}".encode()).hexdigest()[:16]
    
    def mask_sensitive_data(self, patient_data: Dict) -> Dict:
        """Mask sensitive patient information for display"""
        masked = patient_data.copy()
        
        # Mask name (show only initials)
        if 'name' in masked and masked['name']:
            parts = masked['name'].split()
            if len(parts) > 0:
                masked['name_masked'] = ' '.join([f"{p[0]}***" for p in parts])
        
        # Keep patient_id but provide anonymized version
        if 'patient_id' in masked:
            masked['patient_id_anonymous'] = self.anonymize_patient_id(masked['patient_id'])
        
        return masked
    
    def validate_data_access(self, healthcare_worker: str, patient_id: str) -> bool:
        """Validate if healthcare worker has access to patient data"""
        # In production, implement role-based access control
        # For now, allow access if healthcare worker is identified
        return bool(healthcare_worker and len(healthcare_worker.strip()) > 0)
    
    def audit_log(self, action: str, patient_id: str, healthcare_worker: str):
        """Log access to patient data for audit trail"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'patient_id_hash': self.anonymize_patient_id(patient_id),
            'healthcare_worker': healthcare_worker
        }
        # In production, write to secure audit log
        print(f"[AUDIT] {log_entry}")
        return log_entry
    
    def check_data_retention(self, created_at: str, retention_days: int = 2555) -> bool:
        """Check if data is within retention period (7 years default)"""
        created_date = datetime.fromisoformat(created_at)
        retention_date = created_date + timedelta(days=retention_days)
        return datetime.now() < retention_date
    
    def sanitize_export_data(self, data: Dict) -> Dict:
        """Sanitize data for export or reporting"""
        sanitized = data.copy()
        
        # Remove direct identifiers
        identifiers_to_remove = ['name', 'patient_id']
        for identifier in identifiers_to_remove:
            if identifier in sanitized:
                del sanitized[identifier]
        
        # Keep anonymized ID
        if 'patient_id' in data:
            sanitized['anonymous_id'] = self.anonymize_patient_id(data['patient_id'])
        
        return sanitized

# Global privacy manager instance
privacy_manager = PrivacyManager()
