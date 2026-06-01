"""
AI-powered appointment scheduling using OpenAI and real doctor availability data.
"""
import json
import logging
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from django.utils import timezone

from apps.appointments.services import AppointmentService
from apps.ai_services.services.openai_client import OpenAIClient
from apps.ai_services.services.patient_context import build_patient_context

logger = logging.getLogger(__name__)


class AISchedulingService:
    """Recommend optimal appointment slots using real availability and OpenAI."""

    def __init__(self):
        self.openai_client = OpenAIClient()

    def get_available_slots_for_doctors(
        self,
        doctors,
        start_date,
        days_ahead: int = 7,
    ) -> List[Dict[str, Any]]:
        """Collect real available slots from the database."""
        all_slots = []
        for doctor in doctors:
            for day_offset in range(days_ahead):
                check_date = start_date + timedelta(days=day_offset)
                slots = AppointmentService.get_available_slots(doctor, check_date)
                for slot in slots:
                    slot_dt = timezone.make_aware(
                        datetime.combine(check_date, slot['start_time'])
                    )
                    if slot_dt > timezone.now() + timedelta(hours=1):
                        all_slots.append({
                            'doctor_id': doctor.id,
                            'doctor_name': doctor.user.get_full_name(),
                            'specialization': ', '.join(
                                s.name for s in doctor.specializations.all()
                            ),
                            'date': check_date.isoformat(),
                            'start_time': slot['start_time'].strftime('%H:%M'),
                            'end_time': slot['end_time'].strftime('%H:%M'),
                            'datetime': slot_dt.isoformat(),
                        })
        return all_slots

    def recommend_slots(
        self,
        symptoms: str,
        reason: str,
        patient_id: Optional[int] = None,
        doctor_id: Optional[int] = None,
        preferred_date: Optional[str] = None,
        urgency: str = 'normal',
    ) -> Dict[str, Any]:
        """
        Use OpenAI to rank real available slots based on symptoms and urgency.
        All slot data comes from the database — AI only ranks and explains.
        """
        from apps.doctors.models import Doctor

        doctors_qs = Doctor.objects.filter(status='active', is_active=True).select_related('user')
        if doctor_id:
            doctors_qs = doctors_qs.filter(id=doctor_id)

        doctors = list(doctors_qs.prefetch_related('specializations'))
        if not doctors:
            return {'success': False, 'error': 'No active doctors available'}

        start = timezone.now().date()
        if preferred_date:
            try:
                start = datetime.strptime(preferred_date, '%Y-%m-%d').date()
            except ValueError:
                pass

        available_slots = self.get_available_slots_for_doctors(doctors, start, days_ahead=7)
        if not available_slots:
            return {
                'success': False,
                'error': 'No available appointment slots in the next 7 days',
            }

        patient_context = build_patient_context(patient_id) if patient_id else None

        slots_for_ai = available_slots[:30]
        system_prompt = """You are a hospital scheduling assistant. You receive REAL available appointment slots from the hospital database and patient information.

Your job:
1. Rank the top 3 recommended slots based on symptom urgency, doctor specialization match, and earliest appropriate timing
2. Explain why each slot is recommended
3. Flag if symptoms suggest emergency care (recommend ER instead of appointment)

IMPORTANT:
- Only recommend slots from the provided list — never invent times or doctors
- Use evidence-based triage: chest pain, difficulty breathing, stroke symptoms = emergency
- Return valid JSON only

Response format:
{
    "urgency_level": "routine|urgent|emergency",
    "requires_emergency_care": false,
    "emergency_message": "",
    "recommendations": [
        {
            "rank": 1,
            "doctor_id": 1,
            "datetime": "2026-06-02T10:00:00",
            "reason": "Why this slot is best"
        }
    ],
    "scheduling_notes": "General scheduling advice"
}"""

        user_prompt = json.dumps({
            'symptoms': symptoms,
            'reason': reason,
            'requested_urgency': urgency,
            'patient_context': patient_context,
            'available_slots': slots_for_ai,
        }, default=str)

        response = self.openai_client.generate_structured_response(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.2,
            max_tokens=1500,
        )

        if not response.get('success') or not response.get('parsed_content'):
            fallback = sorted(available_slots, key=lambda s: s['datetime'])[:3]
            return {
                'success': True,
                'data': {
                    'urgency_level': urgency,
                    'requires_emergency_care': False,
                    'recommendations': [
                        {
                            'rank': i + 1,
                            'doctor_id': s['doctor_id'],
                            'doctor_name': s['doctor_name'],
                            'datetime': s['datetime'],
                            'date': s['date'],
                            'start_time': s['start_time'],
                            'reason': 'Earliest available slot',
                        }
                        for i, s in enumerate(fallback)
                    ],
                    'scheduling_notes': 'AI ranking unavailable; showing earliest open slots.',
                    'fallback': True,
                },
                'available_slots_count': len(available_slots),
            }

        ai_result = response['parsed_content']

        valid_slot_keys = {
            (s['doctor_id'], s['datetime']) for s in slots_for_ai
        }
        validated = []
        for rec in ai_result.get('recommendations', []):
            key = (rec.get('doctor_id'), rec.get('datetime'))
            if key in valid_slot_keys:
                matching = next(
                    s for s in slots_for_ai
                    if s['doctor_id'] == rec['doctor_id'] and s['datetime'] == rec['datetime']
                )
                rec['doctor_name'] = matching['doctor_name']
                rec['date'] = matching['date']
                rec['start_time'] = matching['start_time']
                validated.append(rec)

        ai_result['recommendations'] = validated[:3]

        return {
            'success': True,
            'data': ai_result,
            'available_slots_count': len(available_slots),
            'model_used': response.get('model'),
        }
