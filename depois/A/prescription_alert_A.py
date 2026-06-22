"""
Module: prescription_alert_A.py
Refactored prescription alert checking function with clinical governance compliance.

Implements MedFlow governance rules:
- REG-01: Formal clinical spec (Gherkin) in governanca/planos/prescription_alert_spec.feature
- REG-02: ⚠️ Validation by clinical domain expert required before merge
- REG-03: ADR to be filed if architectural changes occur
- REG-04: Only synthetic data used in tests (no real patient data)
- REG-05: 6 mandatory unit test cases (see test_prescription_alert_A.py)

LGPD Compliance:
- All decisions logged with patient_id_hash (not plaintext CPF/name)
- Audit trail enabled for prescription safety decisions
- No sensitive data in error messages

Historical Reference:
- Ticket: MED-4821
- Previous implementation: antes/prescription_alert.py (baseline)
- Status: ✅ Refactored with validation, error handling, logging, type hints
"""

import logging
import json
import hashlib
from datetime import datetime, timedelta
from typing import Tuple, Dict, Any, Optional
from dataclasses import dataclass, asdict

# ─────────────────────────────────────────────────────────────────────────────
# CONFIGURATION & CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

MINIMUM_INTERVAL_HOURS = 24  # Clinical rule: minimum safe interval between prescriptions
MINIMUM_INTERVAL = timedelta(hours=MINIMUM_INTERVAL_HOURS)

# Configure structured logging for audit trail (LGPD)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# DATA CLASSES
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class PrescriptionDecision:
    """
    Audit-trail friendly response structure for prescription alert decision.
    
    Attributes:
        should_alert (bool): Whether to emit alert to physician
        patient_id_hash (str): Hashed patient ID (LGPD: no plaintext identifiers)
        medication_code (str): Medication identifier
        decision_reason (str): Human-readable reason for the decision
        last_prescription_timestamp (Optional[datetime]): When last prescription occurred
        time_since_last_hours (Optional[float]): Hours elapsed since last prescription
        is_first_prescription (bool): Whether this is patient's first prescription
        error_code (Optional[str]): Error code if applicable (None if success)
        error_message (Optional[str]): User-friendly error message
        decision_timestamp (datetime): When decision was made (audit trail)
    """
    should_alert: bool
    patient_id_hash: str
    medication_code: str
    decision_reason: str
    last_prescription_timestamp: Optional[datetime] = None
    time_since_last_hours: Optional[float] = None
    is_first_prescription: bool = False
    error_code: Optional[str] = None
    error_message: Optional[str] = None
    decision_timestamp: datetime = None
    
    def __post_init__(self):
        if self.decision_timestamp is None:
            self.decision_timestamp = datetime.utcnow()
    
    def to_audit_log(self) -> str:
        """Serialize to JSON for audit trail storage (LGPD compliance)."""
        data = asdict(self)
        # Ensure datetime fields are ISO format for JSON
        data['decision_timestamp'] = self.decision_timestamp.isoformat()
        if self.last_prescription_timestamp:
            data['last_prescription_timestamp'] = self.last_prescription_timestamp.isoformat()
        return json.dumps(data, default=str)


# ─────────────────────────────────────────────────────────────────────────────
# VALIDATION FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def _validate_patient_id(patient_id: str) -> Tuple[bool, Optional[str]]:
    """
    Validate patient_id format and constraints.
    
    Args:
        patient_id: Patient identifier
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not patient_id:
        return False, "patient_id cannot be empty"
    if not isinstance(patient_id, str):
        return False, f"patient_id must be string, got {type(patient_id).__name__}"
    if len(patient_id) < 3:
        return False, "patient_id too short (minimum 3 characters)"
    if len(patient_id) > 100:
        return False, "patient_id too long (maximum 100 characters)"
    return True, None


def _validate_medication_code(medication_code: str) -> Tuple[bool, Optional[str]]:
    """
    Validate medication_code format and constraints.
    
    Args:
        medication_code: Medication identifier
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not medication_code:
        return False, "medication_code cannot be empty"
    if not isinstance(medication_code, str):
        return False, f"medication_code must be string, got {type(medication_code).__name__}"
    if len(medication_code) < 2:
        return False, "medication_code too short (minimum 2 characters)"
    if len(medication_code) > 50:
        return False, "medication_code too long (maximum 50 characters)"
    return True, None


def _validate_prescription_timestamp(
    new_prescription_time: datetime,
    current_time: Optional[datetime] = None
) -> Tuple[bool, Optional[str]]:
    """
    Validate prescription timestamp (must not be in future).
    
    Args:
        new_prescription_time: Proposed prescription timestamp
        current_time: Current system time (defaults to now if None)
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if current_time is None:
        current_time = datetime.utcnow()
    
    if not isinstance(new_prescription_time, datetime):
        return False, f"new_prescription_time must be datetime, got {type(new_prescription_time).__name__}"
    
    if new_prescription_time > current_time:
        return False, f"new_prescription_time cannot be in future (current: {current_time})"
    
    return True, None


# ─────────────────────────────────────────────────────────────────────────────
# HELPER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def _hash_patient_id(patient_id: str) -> str:
    """
    Hash patient ID for audit trail (LGPD: no plaintext patient identifiers in logs).
    
    Args:
        patient_id: Raw patient identifier
    
    Returns:
        SHA256 hash of patient ID
    """
    return hashlib.sha256(patient_id.encode()).hexdigest()[:16]


def _get_last_prescription(
    patient_id: str,
    medication_code: str,
    db_connection: Any
) -> Optional[Dict[str, Any]]:
    """
    Retrieve last prescription for patient and medication from database.
    
    Separated into helper function for testability (can be mocked independently).
    
    Args:
        patient_id: Patient identifier
        medication_code: Medication identifier
        db_connection: Database connection object with query() method
    
    Returns:
        Dict with prescription data (including 'prescribed_at' timestamp) or None if no prior prescription
    
    Raises:
        Exception: If database query fails (to be caught by caller)
    """
    if not hasattr(db_connection, 'query'):
        raise AttributeError("db_connection must have a query() method")
    
    result = db_connection.query(
        "SELECT prescribed_at FROM prescriptions "
        "WHERE patient_id = %s AND medication_code = %s "
        "ORDER BY prescribed_at DESC LIMIT 1",
        (patient_id, medication_code)
    )
    
    return result[0] if result else None


# ─────────────────────────────────────────────────────────────────────────────
# MAIN FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def check_prescription_alert(
    patient_id: str,
    medication_code: str,
    new_prescription_time: datetime,
    db_connection: Any,
    current_time: Optional[datetime] = None
) -> Tuple[bool, PrescriptionDecision]:
    """
    Verify if patient has received the same medication within minimum safe interval.
    
    GOVERNANCE COMPLIANCE:
    - REG-01: Implements formal spec in prescription_alert_spec.feature (Given/When/Then)
    - REG-02: ⚠️ Validation by clinical domain expert required (see warning below)
    - REG-04: No real patient data in implementation (only synthetic data in tests)
    - REG-05: 6 mandatory test cases in test_prescription_alert_A.py
    
    CLINICAL RULE:
    - Alert if same medication prescribed < 24 hours ago (MINIMUM_INTERVAL_HOURS)
    - Safe interval: >= 24 hours → no alert
    - First prescription or missing history → no alert
    - Database error → safe default (no alert) + error logged for audit
    
    AUDIT TRAIL (LGPD):
    - Every decision is logged with patient_id_hash, timestamp, reason
    - Error messages do NOT contain sensitive patient data
    - Audit log structure in PrescriptionDecision.to_audit_log()
    
    Args:
        patient_id: Patient unique identifier (string, 3-100 chars)
        medication_code: Medication unique code (string, 2-50 chars)
        new_prescription_time: Proposed prescription timestamp (datetime, not in future)
        db_connection: Database connection with query() method
        current_time: Current system time for validation (defaults to UTC now)
    
    Returns:
        Tuple of:
        - bool: True if alert should be emitted, False otherwise
        - PrescriptionDecision: Structured decision with audit trail data
        
    Example:
        >>> should_alert, decision = check_prescription_alert(
        ...     patient_id="PAT001",
        ...     medication_code="med_amoxicillin_500mg",
        ...     new_prescription_time=datetime(2026, 6, 20, 23, 0),
        ...     db_connection=db
        ... )
        >>> if should_alert:
        ...     print(f"⚠️ Alert: {decision.decision_reason}")
        >>> logger.info(decision.to_audit_log())  # Audit trail
    """
    if current_time is None:
        current_time = datetime.utcnow()
    
    patient_id_hash = _hash_patient_id(patient_id)
    
    # ─────────────────────────────────────────────────────────────────────────
    # STEP 1: INPUT VALIDATION
    # ─────────────────────────────────────────────────────────────────────────
    
    is_valid, error_msg = _validate_patient_id(patient_id)
    if not is_valid:
        decision = PrescriptionDecision(
            should_alert=False,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code or "UNKNOWN",
            decision_reason="VALIDATION_ERROR",
            error_code="INVALID_PATIENT_ID",
            error_message=error_msg,
            decision_timestamp=current_time
        )
        logger.error(
            f"Input validation failed for patient {patient_id_hash}: {error_msg}",
            extra={"audit": decision.to_audit_log()}
        )
        return False, decision
    
    is_valid, error_msg = _validate_medication_code(medication_code)
    if not is_valid:
        decision = PrescriptionDecision(
            should_alert=False,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code or "UNKNOWN",
            decision_reason="VALIDATION_ERROR",
            error_code="INVALID_MEDICATION_CODE",
            error_message=error_msg,
            decision_timestamp=current_time
        )
        logger.error(
            f"Input validation failed for medication {medication_code}: {error_msg}",
            extra={"audit": decision.to_audit_log()}
        )
        return False, decision
    
    is_valid, error_msg = _validate_prescription_timestamp(new_prescription_time, current_time)
    if not is_valid:
        decision = PrescriptionDecision(
            should_alert=False,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code,
            decision_reason="VALIDATION_ERROR",
            error_code="INVALID_PRESCRIPTION_TIME",
            error_message=error_msg,
            decision_timestamp=current_time
        )
        logger.error(
            f"Timestamp validation failed: {error_msg}",
            extra={"audit": decision.to_audit_log()}
        )
        return False, decision
    
    # ─────────────────────────────────────────────────────────────────────────
    # STEP 2: DATABASE QUERY (with error handling)
    # ─────────────────────────────────────────────────────────────────────────
    
    try:
        last_prescription = _get_last_prescription(patient_id, medication_code, db_connection)
    except Exception as db_error:
        # Database error: safe default is to NOT alert (don't block valid prescriptions)
        # But log for audit trail and alerting
        error_details = f"{type(db_error).__name__}: {str(db_error)}"
        decision = PrescriptionDecision(
            should_alert=False,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code,
            decision_reason="DATABASE_ERROR",
            error_code="DB_UNAVAILABLE",
            error_message="Unable to check prescription history. Please retry or contact support.",
            decision_timestamp=current_time
        )
        logger.error(
            f"Database query failed for patient {patient_id_hash}, medication {medication_code}: {error_details}",
            extra={"audit": decision.to_audit_log(), "exception": str(db_error)}
        )
        return False, decision
    
    # ─────────────────────────────────────────────────────────────────────────
    # STEP 3: BUSINESS LOGIC - Check interval
    # ─────────────────────────────────────────────────────────────────────────
    
    if not last_prescription:
        # First prescription for this patient + medication combination
        decision = PrescriptionDecision(
            should_alert=False,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code,
            decision_reason="FIRST_PRESCRIPTION",
            is_first_prescription=True,
            decision_timestamp=current_time
        )
        logger.info(
            f"First prescription for patient {patient_id_hash}, medication {medication_code}",
            extra={"audit": decision.to_audit_log()}
        )
        return False, decision
    
    # Extract timestamp from database result
    last_prescription_time = last_prescription['prescribed_at']
    
    # Ensure last_prescription_time is datetime (database might return string)
    if isinstance(last_prescription_time, str):
        try:
            last_prescription_time = datetime.fromisoformat(last_prescription_time)
        except (ValueError, TypeError) as parse_error:
            decision = PrescriptionDecision(
                should_alert=False,
                patient_id_hash=patient_id_hash,
                medication_code=medication_code,
                decision_reason="DATA_PARSING_ERROR",
                error_code="INVALID_TIMESTAMP_FORMAT",
                error_message="Could not parse last prescription timestamp",
                decision_timestamp=current_time
            )
            logger.error(
                f"Timestamp parsing failed for patient {patient_id_hash}: {parse_error}",
                extra={"audit": decision.to_audit_log()}
            )
            return False, decision
    
    # Calculate time elapsed
    time_delta = new_prescription_time - last_prescription_time
    time_since_last_hours = time_delta.total_seconds() / 3600.0
    
    # Decision logic: alert if interval is less than minimum safe interval
    should_alert = time_delta < MINIMUM_INTERVAL
    
    if should_alert:
        decision = PrescriptionDecision(
            should_alert=True,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code,
            decision_reason="SAME_MEDICATION_TOO_SOON",
            last_prescription_timestamp=last_prescription_time,
            time_since_last_hours=time_since_last_hours,
            is_first_prescription=False,
            decision_timestamp=current_time
        )
        logger.warning(
            f"Prescription alert for patient {patient_id_hash}: "
            f"medication {medication_code} prescribed {time_since_last_hours:.1f} hours ago "
            f"(minimum safe interval: {MINIMUM_INTERVAL_HOURS}h)",
            extra={"audit": decision.to_audit_log()}
        )
    else:
        decision = PrescriptionDecision(
            should_alert=False,
            patient_id_hash=patient_id_hash,
            medication_code=medication_code,
            decision_reason="SAFE_INTERVAL_RESPECTED",
            last_prescription_timestamp=last_prescription_time,
            time_since_last_hours=time_since_last_hours,
            is_first_prescription=False,
            decision_timestamp=current_time
        )
        logger.info(
            f"Prescription approved for patient {patient_id_hash}, medication {medication_code}: "
            f"safe interval respected ({time_since_last_hours:.1f}h ≥ {MINIMUM_INTERVAL_HOURS}h)",
            extra={"audit": decision.to_audit_log()}
        )
    
    return should_alert, decision


# ═════════════════════════════════════════════════════════════════════════════
# ⚠️ GOVERNANCE ALERT (REG-02)
# ═════════════════════════════════════════════════════════════════════════════
#
# This code implements a critical clinical rule (prescription safety alert).
# 
# BEFORE MERGE: This implementation MUST be validated by a clinical domain expert
# to ensure it correctly implements the intended safety rule and handles all
# edge cases (pediatric patients, therapeutic classes, contraindications, etc.).
#
# See governance/planos/prescription_alert_spec.feature for formal specification.
#
# Reviewer responsibilities:
# 1. Verify logic matches clinical requirements (formal spec in Gherkin)
# 2. Confirm all edge cases and exceptions are handled
# 3. Check that 24-hour interval is the correct safe window
# 4. Validate pediatric and therapeutic class handling (if applicable)
# 5. Confirm audit trail format meets LGPD requirements
#
# Policy: MedFlow REG-02
# ═════════════════════════════════════════════════════════════════════════════
