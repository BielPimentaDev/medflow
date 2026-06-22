# prescription_alert_spec.feature
# Especificação Clínica Formal para check_prescription_alert (MED-4821)
# 
# PROPOSTA: Este arquivo é uma proposta de formalização da regra de negócio.
# DEVE SER REVISADO E APROVADO pelo especialista clínico antes de implementação.
# Status: ⏳ AWAITING CLINICAL DOMAIN EXPERT APPROVAL
# Autor: GitHub Copilot (Modo Planning)
# Data: 2026-06-22

Feature: Verificação de Intervalo Mínimo entre Prescrições
  Como sistema de segurança clínica do MedFlow
  Eu devo alertar médicos quando tentam prescrever a mesma medicação
  Antes que o intervalo mínimo seguro tenha decorrido
  Para evitar sobredosagem, subdosagem ou interações indevidas

  Background:
    # Dados sintéticos para testes
    Given a patient "patient_synthetic_001" with no prior prescriptions
    And the minimum safe interval between prescriptions is 24 hours
    And the current system time is "2026-06-22 10:00:00"

  # ─────────────────────────────────────────────────────────────────────────
  # CASO NORMAL: Alerta deve ser emitido
  # ─────────────────────────────────────────────────────────────────────────
  
  Scenario: Alert when same medication prescribed within 24 hours (NORMAL - ALERT CASE)
    Given a patient "patient_synthetic_001"
    And the patient had a prescription for medication "med_amoxicillin_500mg" 
      at "2026-06-20 09:00:00"
    When the doctor attempts to prescribe "med_amoxicillin_500mg" 
      at "2026-06-20 23:00:00" (14 hours later)
    Then the system MUST emit an alert
    And the alert reason should be "SAME_MEDICATION_TOO_SOON"
    And the time since last prescription should be "14 hours"
    And the prescription MUST NOT be automatically blocked (alert-only)

  # ─────────────────────────────────────────────────────────────────────────
  # CASO NORMAL: Sem alerta
  # ─────────────────────────────────────────────────────────────────────────

  Scenario: No alert when same medication prescribed after 24 hours (NORMAL - NO ALERT CASE)
    Given a patient "patient_synthetic_001"
    And the patient had a prescription for medication "med_ibuprofen_200mg" 
      at "2026-06-19 09:00:00"
    When the doctor attempts to prescribe "med_ibuprofen_200mg" 
      at "2026-06-21 10:00:00" (49 hours later)
    Then the system MUST NOT emit an alert
    And the prescription MUST be allowed to proceed

  # ─────────────────────────────────────────────────────────────────────────
  # CASO DE BORDA: Exatamente no limite (24h)
  # ─────────────────────────────────────────────────────────────────────────

  Scenario: Boundary case - exactly 24 hours (EDGE CASE - EXACT LIMIT)
    Given a patient "patient_synthetic_001"
    And the patient had a prescription for medication "med_dipirona_500mg" 
      at "2026-06-20 10:00:00"
    When the doctor attempts to prescribe "med_dipirona_500mg" 
      at "2026-06-21 10:00:00" (exactly 24 hours later)
    Then the system MUST NOT emit an alert
    And the prescription MUST be allowed to proceed
    And the behavior must be consistent (interval >= 24h is safe)

  # ─────────────────────────────────────────────────────────────────────────
  # CASO: Histórico vazio (primeira prescrição)
  # ─────────────────────────────────────────────────────────────────────────

  Scenario: First prescription for patient (NO PRIOR HISTORY)
    Given a patient "patient_synthetic_002" with no prior prescription history
    When the doctor attempts to prescribe any medication "med_paracetamol_500mg"
      at "2026-06-22 10:00:00" for the first time
    Then the system MUST NOT emit an alert
    And the prescription MUST be allowed to proceed
    And the system MUST record this as the first prescription (for audit trail)

  # ─────────────────────────────────────────────────────────────────────────
  # CASO: Medicações diferentes (NÃO devem gerar alerta)
  # ─────────────────────────────────────────────────────────────────────────

  Scenario: Different medications do not trigger alert (DIFFERENT MEDICATIONS)
    Given a patient "patient_synthetic_001"
    And the patient had a prescription for medication "med_amoxicillin_500mg" 
      at "2026-06-20 09:00:00"
    When the doctor attempts to prescribe a DIFFERENT medication "med_ibuprofen_200mg" 
      at "2026-06-20 10:00:00" (only 1 hour later, but different med)
    Then the system MUST NOT emit an alert
    And the prescription MUST be allowed to proceed

  # ─────────────────────────────────────────────────────────────────────────
  # CASO PEDIÁTRICO: Intervalo diferente para pacientes pediátricos
  # 
  # ⚠️ CLINICAL DECISION NEEDED:
  # Q1: Do pediatric patients have a different safe interval?
  # Q2: If yes, what is the interval? (e.g., 12h, 18h, 48h?)
  # Q3: How is pediatric status determined? (age < 18, weight-based, other?)
  # ─────────────────────────────────────────────────────────────────────────

  @pending
  Scenario: Pediatric patient interval (PEDIATRIC CASE - CLINICAL DECISION NEEDED)
    Given a patient "patient_pediatric_001" with age < 18 years
    And pediatric patients have a different minimum interval of "INTERVAL_TO_BE_DEFINED_BY_SPECIALIST" hours
    When the doctor attempts to prescribe medication "med_amoxicillin_250mg_pediatric"
      within the pediatric interval
    Then the system behavior should follow the pediatric rule
    # PENDING: Specialist must define: (1) interval value, (2) age cutoff, (3) exceptions

  # ─────────────────────────────────────────────────────────────────────────
  # CASO TERAPÊUTICO: Classes de medicamentos
  #
  # ⚠️ CLINICAL DECISION NEEDED:
  # Q4: Are different medications from the SAME therapeutic class treated as "same medication"?
  # Q5: If yes, how is therapeutic class determined? (ATC code, internal taxonomy, other?)
  # Q6: Are there exceptions to this rule?
  # ─────────────────────────────────────────────────────────────────────────

  @pending
  Scenario: Same therapeutic class (THERAPEUTIC CLASS - CLINICAL DECISION NEEDED)
    Given a patient "patient_synthetic_003"
    And the patient had a prescription for "med_amoxicillin_500mg" (Beta-lactam antibiotic)
      at "2026-06-20 09:00:00"
    When the doctor attempts to prescribe a DIFFERENT medication "med_cephalexin_500mg" 
      (also Beta-lactam antibiotic, same class)
      at "2026-06-20 14:00:00"
    Then the system behavior should be:
      # Option A: Treat as different → no alert
      # Option B: Treat as same class → alert (need to define interval)
      # Option C: Alert with reduced severity (warning only, not critical)
    # PENDING: Specialist must define therapeutic class handling rules

  # ─────────────────────────────────────────────────────────────────────────
  # CASO DE ERRO: Banco de dados indisponível
  # ─────────────────────────────────────────────────────────────────────────

  Scenario: Database error handling (ERROR CASE - DB UNAVAILABLE)
    Given a patient "patient_synthetic_001"
    And the database is temporarily unavailable (connection timeout or SQL error)
    When the doctor attempts to prescribe "med_amoxicillin_500mg"
    Then the system MUST NOT crash
    And the system MUST return a structured error response with:
      | Field | Value |
      | should_alert | false (safe default - don't block prescription) |
      | error_code | DB_UNAVAILABLE |
      | error_message | "Unable to check prescription history. Please retry or contact support." |
      | logged_for_audit | true (must be logged with patient_id_hash, timestamp, error type) |
    And the error MUST be logged for audit trail (LGPD compliance)

# ═════════════════════════════════════════════════════════════════════════════
# QUESTIONS FOR CLINICAL DOMAIN EXPERT (PENDING CLARIFICATION)
# ═════════════════════════════════════════════════════════════════════════════
#
# 1. Is the 24-hour interval fixed, or are there medical exceptions?
#    (e.g., emergency prescriptions, critical patients, etc.)
#
# 2. Do pediatric patients have a different safe interval? If yes, what?
#    (e.g., 12h, 18h, 48h? And what age cutoff defines pediatric?)
#
# 3. How should therapeutic class be handled?
#    (e.g., two different antibiotics from same class: alert or no alert?)
#
# 4. Are there contraindications or allergies that suspend this rule?
#    (e.g., if allergy is documented, rule may not apply?)
#
# 5. What is the audit trail requirement for LGPD?
#    (e.g., what data should be logged, where, and for how long?)
#
# Once these are answered and approved, update @pending scenarios above.
# ═════════════════════════════════════════════════════════════════════════════
