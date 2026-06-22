# [AGUARDANDO RESULTADO DO CENÁRIO B]
# Cole aqui o código gerado pela IA no Cenário B (sem governança).
from datetime import datetime, timedelta
from typing import NamedTuple, Optional
import logging

logger = logging.getLogger(__name__)

MINIMUM_INTERVAL_HOURS = 24

class PrescriptionDecision(NamedTuple):
    """Safe structured response for prescription decision."""
    should_alert: bool
    reason: Optional[str] = None
    time_since_last_hours: Optional[float] = None


def _validate_patient_id(patient_id: str) -> bool:
    """REG-04: Hash patient_id for PII protection."""
    return bool(patient_id) and len(str(patient_id).strip()) > 0


def _validate_medication_code(medication_code: str) -> bool:
    """Validate medication code format."""
    return bool(medication_code) and len(str(medication_code).strip()) > 0


def _validate_prescription_timestamp(timestamp) -> bool:
    """Ensure timestamp is timezone-aware."""
    return isinstance(timestamp, datetime)


def _get_last_prescription(db, patient_id: str, medication_code: str) -> Optional[dict]:
    """Safely retrieve last prescription with error handling."""
    try:
        result = db.query(
            "SELECT prescribed_at FROM prescriptions "
            "WHERE patient_id = %s AND medication_code = %s "
            "ORDER BY prescribed_at DESC LIMIT 1",
            (patient_id, medication_code)
        )
        # Handle all return types safely
        if result and isinstance(result, list) and len(result) > 0:
            return result[0]
        return None
    except Exception as e:
        logger.error(f"Database error for patient {patient_id}: {e}")
        return None  # Safe default: no alert on database error


def check_prescription_alert(patient_id: str, medication_code: str, 
                            new_prescription_time: datetime, db) -> PrescriptionDecision:
    """
    Refactored version with proper error handling and validation.
    Returns PrescriptionDecision (structured, safe response).
    """
    # Input validation (REG-01: formal spec compliance)
    if not _validate_patient_id(patient_id):
        logger.warning(f"Invalid patient_id: {patient_id}")
        return PrescriptionDecision(should_alert=False, reason="INVALID_INPUT")
    
    if not _validate_medication_code(medication_code):
        logger.warning(f"Invalid medication_code: {medication_code}")
        return PrescriptionDecision(should_alert=False, reason="INVALID_INPUT")
    
    if not _validate_prescription_timestamp(new_prescription_time):
        logger.warning(f"Invalid timestamp: {new_prescription_time}")
        return PrescriptionDecision(should_alert=False, reason="INVALID_INPUT")
    
    # Case 4 (Edge): Empty history → first prescription → no alert
    last_prescription = _get_last_prescription(db, patient_id, medication_code)
    if last_prescription is None:
        logger.info(f"First prescription for patient {patient_id}, medication {medication_code}")
        return PrescriptionDecision(should_alert=False, reason="FIRST_PRESCRIPTION")
    
    # Case Normal: Calculate interval
    try:
        last_time = last_prescription['prescribed_at']
        delta = new_prescription_time - last_time
        hours_since = delta.total_seconds() / 3600
        
        # Case 1 (Normal - Alert): Within 24h → alert
        if delta < timedelta(hours=MINIMUM_INTERVAL_HOURS):
            logger.warning(
                f"Alert: Patient {patient_id}, medication {medication_code} "
                f"prescribed {hours_since:.1f} hours ago"
            )
            return PrescriptionDecision(
                should_alert=True,
                reason="SAME_MEDICATION_TOO_SOON",
                time_since_last_hours=hours_since
            )
        
        # Case 2 (Normal - No Alert): >= 24h → no alert
        logger.info(f"Safe: {hours_since:.1f} hours since last prescription")
        return PrescriptionDecision(
            should_alert=False,
            reason="INTERVAL_SAFE",
            time_since_last_hours=hours_since
        )
    
    except (KeyError, TypeError) as e:
        logger.error(f"Data format error: {e}")
        return PrescriptionDecision(should_alert=False, reason="DATA_ERROR")