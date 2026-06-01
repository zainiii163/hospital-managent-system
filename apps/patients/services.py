"""
Patient service layer for business logic.
"""
from typing import List, Optional, Dict, Any
from django.db import transaction
from django.utils import timezone
from django.core.exceptions import ValidationError
from services.base import BaseService
from repositories.base import BaseRepository
from .models import (
    Patient, MedicalRecord, VitalSigns, Allergy, EmergencyContact,
    MedicalReport, Prescription, PatientTimeline
)


class PatientRepository(BaseRepository[Patient]):
    """Repository for Patient model."""
    def __init__(self):
        super().__init__(Patient)
    
    def search_patients(self, query: str) -> List[Patient]:
        """Search patients by name, ID, or phone."""
        search_fields = ['user__first_name', 'user__last_name', 'patient_id', 'phone_number']
        return self.search(search_fields, query)
    
    def get_active_patients(self) -> List[Patient]:
        """Get all active patients."""
        return self.get_all(filters={'is_active': True})
    
    def get_by_blood_group(self, blood_group: str) -> List[Patient]:
        """Get patients by blood group."""
        return self.get_all(filters={'blood_group': blood_group})


class PatientService(BaseService[Patient]):
    """Service for Patient business logic."""
    def __init__(self):
        super().__init__(Patient)
        self.repository = PatientRepository()
    
    def register_patient(self, user, **kwargs) -> Patient:
        """Register a new patient with timeline event."""
        with transaction.atomic():
            # Generate patient ID
            patient_id = self._generate_patient_id()
            kwargs['patient_id'] = patient_id
            kwargs['user'] = user
            
            patient = self.create(**kwargs)
            
            # Create timeline event
            PatientTimeline.objects.create(
                patient=patient,
                event_type='registration',
                title='Patient Registration',
                description=f'Patient {patient.user.get_full_name()} registered',
                performed_by=user,
                metadata={'patient_id': patient_id}
            )
            
            return patient
    
    def update_patient(self, patient_id: int, **kwargs) -> Patient:
        """Update patient information."""
        patient = self.get_by_id(patient_id)
        if not patient:
            raise ValidationError("Patient not found.")
        
        # Create timeline event for update
        PatientTimeline.objects.create(
            patient=patient,
            event_type='other',
            title='Profile Updated',
            description='Patient profile information updated',
            metadata={'updated_fields': list(kwargs.keys())}
        )
        
        return self.update(patient, **kwargs)
    
    def deactivate_patient(self, patient_id: int) -> Patient:
        """Deactivate a patient account."""
        patient = self.get_by_id(patient_id)
        if not patient:
            raise ValidationError("Patient not found.")
        
        return self.update(patient, is_active=False)
    
    def get_patient_statistics(self, patient_id: int) -> Dict[str, Any]:
        """Get comprehensive patient statistics."""
        patient = self.get_by_id(patient_id)
        if not patient:
            raise ValidationError("Patient not found.")
        
        return {
            'total_medical_records': patient.medical_records.count(),
            'total_prescriptions': patient.prescriptions.filter(is_active=True).count(),
            'total_reports': patient.medical_reports.count(),
            'active_allergies': patient.allergies.filter(is_active=True).count(),
            'emergency_contacts': patient.emergency_contacts.count(),
            'vital_signs_records': patient.vital_signs.count(),
            'timeline_events': patient.timeline_events.count(),
        }
    
    def _generate_patient_id(self) -> str:
        """Generate unique patient ID."""
        from datetime import datetime
        prefix = f"PAT{datetime.now().strftime('%Y%m')}"
        last_patient = Patient.objects.filter(patient_id__startswith=prefix).order_by('-patient_id').first()
        
        if last_patient:
            last_number = int(last_patient.patient_id[-4:])
            new_number = last_number + 1
        else:
            new_number = 1
        
        return f"{prefix}{new_number:04d}"


class MedicalRecordService(BaseService[MedicalRecord]):
    """Service for MedicalRecord business logic."""
    def __init__(self):
        super().__init__(MedicalRecord)
    
    def create_medical_record(self, patient: Patient, doctor, **kwargs) -> MedicalRecord:
        """Create a new medical record with timeline event."""
        with transaction.atomic():
            kwargs['patient'] = patient
            kwargs['doctor'] = doctor
            record = self.create(**kwargs)
            
            # Create timeline event
            PatientTimeline.objects.create(
                patient=patient,
                event_type='medical_record',
                title='Medical Record Created',
                description=f'Medical record created by Dr. {doctor.get_full_name()}',
                performed_by=doctor,
                related_record_id=record.id,
                related_record_type='MedicalRecord'
            )
            
            return record
    
    def get_patient_medical_history(self, patient_id: int) -> List[MedicalRecord]:
        """Get complete medical history for a patient."""
        patient = Patient.objects.get(id=patient_id)
        return self.get_all(
            filters={'patient': patient},
            order_by=['-visit_date']
        )


class VitalSignsService(BaseService[VitalSigns]):
    """Service for VitalSigns business logic."""
    def __init__(self):
        super().__init__(VitalSigns)
    
    def record_vital_signs(self, patient: Patient, recorded_by, **kwargs) -> VitalSigns:
        """Record vital signs with timeline event."""
        with transaction.atomic():
            kwargs['patient'] = patient
            kwargs['recorded_by'] = recorded_by
            vital_signs = self.create(**kwargs)
            
            # Create timeline event
            PatientTimeline.objects.create(
                patient=patient,
                event_type='vital_signs',
                title='Vital Signs Recorded',
                description='Vital signs recorded',
                performed_by=recorded_by,
                related_record_id=vital_signs.id,
                related_record_type='VitalSigns'
            )
            
            return vital_signs
    
    def get_latest_vital_signs(self, patient_id: int) -> Optional[VitalSigns]:
        """Get the latest vital signs for a patient."""
        patient = Patient.objects.get(id=patient_id)
        return patient.vital_signs.order_by('-recorded_at').first()


class AllergyService(BaseService[Allergy]):
    """Service for Allergy business logic."""
    def __init__(self):
        super().__init__(Allergy)
    
    def add_allergy(self, patient: Patient, **kwargs) -> Allergy:
        """Add an allergy for a patient."""
        kwargs['patient'] = patient
        return self.create(**kwargs)
    
    def get_active_allergies(self, patient_id: int) -> List[Allergy]:
        """Get all active allergies for a patient."""
        patient = Patient.objects.get(id=patient_id)
        return self.get_all(filters={'patient': patient, 'is_active': True})


class EmergencyContactService(BaseService[EmergencyContact]):
    """Service for EmergencyContact business logic."""
    def __init__(self):
        super().__init__(EmergencyContact)
    
    def add_emergency_contact(self, patient: Patient, **kwargs) -> EmergencyContact:
        """Add an emergency contact for a patient."""
        # If this is the primary contact, unset others
        if kwargs.get('is_primary', False):
            EmergencyContact.objects.filter(patient=patient, is_primary=True).update(is_primary=False)
        
        kwargs['patient'] = patient
        return self.create(**kwargs)


class MedicalReportService(BaseService[MedicalReport]):
    """Service for MedicalReport business logic."""
    def __init__(self):
        super().__init__(MedicalReport)
    
    def upload_report(self, patient: Patient, uploaded_by, **kwargs) -> MedicalReport:
        """Upload a medical report with timeline event."""
        with transaction.atomic():
            kwargs['patient'] = patient
            kwargs['uploaded_by'] = uploaded_by
            report = self.create(**kwargs)
            
            # Create timeline event
            PatientTimeline.objects.create(
                patient=patient,
                event_type='report_upload',
                title=f'Report Uploaded: {report.title}',
                description=f'Medical report ({report.get_report_type_display()}) uploaded',
                performed_by=uploaded_by,
                related_record_id=report.id,
                related_record_type='MedicalReport'
            )
            
            return report
    
    def get_patient_reports(self, patient_id: int, report_type: str = None) -> List[MedicalReport]:
        """Get reports for a patient, optionally filtered by type."""
        patient = Patient.objects.get(id=patient_id)
        filters = {'patient': patient}
        if report_type:
            filters['report_type'] = report_type
        
        return self.get_all(filters=filters, order_by=['-report_date', '-created_at'])


class PrescriptionService(BaseService[Prescription]):
    """Service for Prescription business logic."""
    def __init__(self):
        super().__init__(Prescription)
    
    def create_prescription(self, patient: Patient, doctor, **kwargs) -> Prescription:
        """Create a prescription with timeline event."""
        with transaction.atomic():
            kwargs['patient'] = patient
            kwargs['doctor'] = doctor
            prescription = self.create(**kwargs)
            
            # Create timeline event
            PatientTimeline.objects.create(
                patient=patient,
                event_type='prescription',
                title=f'Prescription: {prescription.medication_name}',
                description=f'Prescription created by Dr. {doctor.get_full_name()}',
                performed_by=doctor,
                related_record_id=prescription.id,
                related_record_type='Prescription'
            )
            
            return prescription
    
    def get_active_prescriptions(self, patient_id: int) -> List[Prescription]:
        """Get all active prescriptions for a patient."""
        patient = Patient.objects.get(id=patient_id)
        return self.get_all(
            filters={'patient': patient, 'is_active': True},
            order_by=['-created_at']
        )
    
    def deactivate_prescription(self, prescription_id: int) -> Prescription:
        """Deactivate a prescription."""
        prescription = self.get_by_id(prescription_id)
        if not prescription:
            raise ValidationError("Prescription not found.")
        
        return self.update(prescription, is_active=False)


class PatientTimelineService(BaseService[PatientTimeline]):
    """Service for PatientTimeline business logic."""
    def __init__(self):
        super().__init__(PatientTimeline)
    
    def get_patient_timeline(self, patient_id: int, limit: int = 50) -> List[PatientTimeline]:
        """Get timeline events for a patient."""
        patient = Patient.objects.get(id=patient_id)
        return self.get_all(
            filters={'patient': patient},
            order_by=['-timestamp']
        )[:limit]
    
    def add_timeline_event(self, patient: Patient, event_type: str, title: str, 
                          description: str = None, performed_by=None, 
                          related_record_id: int = None, related_record_type: str = None,
                          metadata: Dict = None) -> PatientTimeline:
        """Add a timeline event for a patient."""
        kwargs = {
            'patient': patient,
            'event_type': event_type,
            'title': title,
            'description': description,
            'performed_by': performed_by,
            'related_record_id': related_record_id,
            'related_record_type': related_record_type,
            'metadata': metadata or {}
        }
        return self.create(**kwargs)
