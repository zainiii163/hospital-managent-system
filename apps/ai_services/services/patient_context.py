"""Build real patient context from database records for AI services."""
from typing import Any, Dict, Optional


def get_patient_by_id(patient_id) -> Optional['Patient']:
    """Resolve patient by numeric id or patient_id string."""
    from apps.patients.models import Patient

    if patient_id is None:
        return None

    try:
        if isinstance(patient_id, int) or str(patient_id).isdigit():
            return Patient.objects.select_related('user').get(pk=int(patient_id))
        return Patient.objects.select_related('user').get(patient_id=str(patient_id))
    except Patient.DoesNotExist:
        return None


def build_patient_context(patient_id) -> Optional[Dict[str, Any]]:
    """
    Load patient medical data from the database for AI analysis.
    Returns structured context used in OpenAI prompts.
    """
    patient = get_patient_by_id(patient_id)
    if not patient:
        return None

    latest_vitals = patient.vital_signs.order_by('-recorded_at').first()
    vitals_data = None
    if latest_vitals:
        vitals_data = {
            'recorded_at': latest_vitals.recorded_at.isoformat(),
            'temperature_c': latest_vitals.temperature,
            'blood_pressure': (
                f"{latest_vitals.blood_pressure_systolic}/"
                f"{latest_vitals.blood_pressure_diastolic}"
            ),
            'heart_rate_bpm': latest_vitals.heart_rate,
            'oxygen_saturation_pct': latest_vitals.oxygen_saturation,
            'weight_kg': latest_vitals.weight,
            'height_cm': latest_vitals.height,
        }

    allergies = list(
        patient.allergy_records.filter(is_active=True).values(
            'allergen', 'severity', 'reaction'
        )
    )
    if not allergies and patient.allergies_text:
        allergies = [{'allergen': patient.allergies_text, 'severity': 'unknown', 'reaction': ''}]

    recent_records = []
    for record in patient.medical_records.order_by('-visit_date')[:5]:
        recent_records.append({
            'visit_date': record.visit_date.isoformat(),
            'chief_complaint': record.chief_complaint,
            'diagnosis': record.diagnosis,
            'symptoms': record.symptoms,
            'treatment': record.treatment,
            'prescription': record.prescription,
        })

    active_prescriptions = list(
        patient.medical_prescriptions.filter(is_active=True).values(
            'medication_name', 'dosage', 'frequency', 'start_date'
        )[:10]
    )

    pending_lab = list(
        patient.lab_requests.filter(status__in=['pending', 'in_progress']).values(
            'request_id', 'status', 'clinical_notes'
        )[:5]
    )

    return {
        'patient_id': patient.patient_id,
        'database_id': patient.id,
        'name': patient.user.get_full_name(),
        'age': patient.age,
        'gender': patient.gender,
        'blood_group': patient.blood_group,
        'allergies': allergies,
        'chronic_conditions': patient.chronic_conditions,
        'insurance_provider': patient.insurance_provider,
        'insurance_number': patient.insurance_number,
        'latest_vitals': vitals_data,
        'recent_medical_records': recent_records,
        'active_prescriptions': active_prescriptions,
        'pending_lab_requests': pending_lab,
    }


def merge_patient_context_into_request(data: dict) -> dict:
    """
    If patient_id is in request data, load DB context and fill missing fields.
    Returns updated data dict.
    """
    patient_id = data.get('patient_id')
    if not patient_id:
        return data

    context = build_patient_context(patient_id)
    if not context:
        return data

    if not data.get('patient_age'):
        data['patient_age'] = context['age']
    if not data.get('patient_gender'):
        data['patient_gender'] = context['gender']

    extra = data.get('additional_context', '') or ''
    context_summary = (
        f"Patient: {context['name']} (ID: {context['patient_id']}), "
        f"Age: {context['age']}, Blood Group: {context['blood_group']}. "
        f"Chronic conditions: {context['chronic_conditions'] or 'None'}. "
        f"Allergies: {', '.join(a['allergen'] for a in context['allergies']) or 'None'}. "
    )
    if context['latest_vitals']:
        v = context['latest_vitals']
        context_summary += (
            f"Latest vitals: BP {v['blood_pressure']}, HR {v['heart_rate_bpm']} bpm, "
            f"SpO2 {v['oxygen_saturation_pct']}%. "
        )
    if context['recent_medical_records']:
        latest = context['recent_medical_records'][0]
        context_summary += f"Recent diagnosis: {latest['diagnosis']}. "

    data['additional_context'] = (extra + ' ' + context_summary).strip()
    data['_patient_context'] = context
    return data
