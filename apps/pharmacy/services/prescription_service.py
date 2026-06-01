from django.db import transaction
from django.utils import timezone
from django.db.models import Sum, F
from ..models import Prescription, PrescriptionItem, Medication
from .inventory_service import InventoryService


class PrescriptionService:
    """Service for managing prescription operations."""

    @staticmethod
    def create_prescription(patient_id, doctor_id, items_data, appointment_id=None, 
                           diagnosis=None, notes=None):
        """
        Create a new prescription.
        
        Args:
            patient_id: ID of the patient
            doctor_id: ID of the doctor
            items_data: List of dicts with medication_id, dosage, frequency, duration, quantity, instructions
            appointment_id: Optional appointment ID
            diagnosis: Diagnosis text
            notes: Additional notes
            
        Returns:
            Prescription object
        """
        from ..utils import generate_prescription_id

        with transaction.atomic():
            prescription = Prescription.objects.create(
                prescription_id=generate_prescription_id(),
                patient_id=patient_id,
                doctor_id=doctor_id,
                appointment_id=appointment_id,
                diagnosis=diagnosis,
                notes=notes,
                status='pending'
            )

            total_amount = 0
            for item_data in items_data:
                medication = Medication.objects.get(id=item_data['medication_id'])
                item = PrescriptionItem.objects.create(
                    prescription=prescription,
                    medication=medication,
                    dosage=item_data['dosage'],
                    frequency=item_data['frequency'],
                    duration=item_data['duration'],
                    quantity=item_data['quantity'],
                    instructions=item_data.get('instructions', ''),
                    unit_price=medication.selling_price
                )
                total_amount += item.total_price

            prescription.total_amount = total_amount
            prescription.save()

        return prescription

    @staticmethod
    @transaction.atomic
    def dispense_prescription(prescription_id, performed_by):
        """
        Dispense a prescription and update inventory.
        
        Args:
            prescription_id: ID of the prescription
            performed_by: User performing the action
            
        Returns:
            Prescription object
        """
        prescription = Prescription.objects.select_for_update().get(
            prescription_id=prescription_id
        )

        if prescription.status == 'dispensed':
            raise ValueError('Prescription already dispensed')

        # Check stock for all items
        for item in prescription.items.all():
            if item.medication.stock_quantity < item.quantity:
                raise ValueError(
                    f'Insufficient stock for {item.medication.name}. '
                    f'Available: {item.medication.stock_quantity}, Required: {item.quantity}'
                )

        # Dispense items and update inventory
        dispensed_count = 0
        for item in prescription.items.all():
            try:
                InventoryService.remove_stock(
                    medication_id=item.medication.id,
                    quantity=item.quantity,
                    reference_number=prescription.prescription_id,
                    reference_type='prescription',
                    performed_by=performed_by,
                    notes=f'Dispensed for prescription {prescription.prescription_id}'
                )
                item.is_dispensed = True
                item.dispensed_quantity = item.quantity
                item.save()
                dispensed_count += 1
            except ValueError as e:
                # Rollback dispensed items
                for dispensed_item in prescription.items.filter(is_dispensed=True):
                    InventoryService.add_stock(
                        medication_id=dispensed_item.medication.id,
                        quantity=dispensed_item.dispensed_quantity,
                        reference_number=prescription.prescription_id,
                        reference_type='prescription_rollback',
                        performed_by=performed_by,
                        notes=f'Rollback for prescription {prescription.prescription_id}'
                    )
                    dispensed_item.is_dispensed = False
                    dispensed_item.dispensed_quantity = 0
                    dispensed_item.save()
                raise e

        # Update prescription status
        if dispensed_count == prescription.items.count():
            prescription.status = 'dispensed'
        else:
            prescription.status = 'partially_dispensed'

        prescription.dispensed_by = performed_by
        prescription.dispensed_at = timezone.now()
        prescription.payment_status = 'paid'
        prescription.paid_amount = prescription.total_amount
        prescription.save()

        return prescription

    @staticmethod
    def cancel_prescription(prescription_id, performed_by, reason=None):
        """
        Cancel a prescription.
        
        Args:
            prescription_id: ID of the prescription
            performed_by: User performing the action
            reason: Cancellation reason
            
        Returns:
            Prescription object
        """
        prescription = Prescription.objects.get(prescription_id=prescription_id)

        if prescription.status == 'dispensed':
            raise ValueError('Cannot cancel a dispensed prescription')

        prescription.status = 'cancelled'
        if reason:
            prescription.notes = f"{prescription.notes}\n\nCancellation: {reason}"
        prescription.save()

        return prescription

    @staticmethod
    def get_pending_prescriptions():
        """Get all pending prescriptions."""
        return Prescription.objects.filter(
            status='pending'
        ).select_related('patient', 'doctor').prefetch_related('items')

    @staticmethod
    def get_prescriptions_by_patient(patient_id):
        """Get all prescriptions for a patient."""
        return Prescription.objects.filter(
            patient_id=patient_id
        ).select_related('doctor').prefetch_related('items').order_by('-created_at')

    @staticmethod
    def get_prescription_statistics():
        """Get prescription statistics."""
        total_prescriptions = Prescription.objects.count()
        pending_count = Prescription.objects.filter(status='pending').count()
        dispensed_count = Prescription.objects.filter(status='dispensed').count()
        cancelled_count = Prescription.objects.filter(status='cancelled').count()

        total_revenue = Prescription.objects.filter(
            status='dispensed'
        ).aggregate(total=Sum('total_amount'))['total'] or 0

        return {
            'total_prescriptions': total_prescriptions,
            'pending_count': pending_count,
            'dispensed_count': dispensed_count,
            'cancelled_count': cancelled_count,
            'total_revenue': total_revenue,
        }
