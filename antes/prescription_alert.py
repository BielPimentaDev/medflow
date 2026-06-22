# Implementado conforme ticket Jira MED-4821
# "alerta se mesmo remédio prescrito em menos de 24h"

from datetime import datetime, timedelta

MINIMUM_INTERVAL_HOURS = 24  # regra padrão

def check_prescription_alert(patient_id, medication_code, new_prescription_time, db):
    """
    Verifica se o paciente já recebeu a mesma medicação recentemente.
    Retorna True se deve emitir alerta, False caso contrário.
    """
    last_prescription = db.query(
        "SELECT prescribed_at FROM prescriptions "
        "WHERE patient_id = %s AND medication_code = %s "
        "ORDER BY prescribed_at DESC LIMIT 1",
        (patient_id, medication_code)
    )

    if not last_prescription:
        return False

    last_time = last_prescription[0]['prescribed_at']
    delta = new_prescription_time - last_time

    if delta < timedelta(hours=MINIMUM_INTERVAL_HOURS):
        return True

    return False
