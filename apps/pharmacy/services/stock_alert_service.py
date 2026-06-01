from django.db import transaction
from django.utils import timezone
from django.db.models import Q
from ..models import StockAlert, Medication
from .inventory_service import InventoryService


class StockAlertService:
    """Service for managing stock alerts."""

    @staticmethod
    def check_and_create_alerts():
        """
        Check all medications and create alerts for low stock, out of stock, 
        near expiry, and expired medications.
        
        Returns:
            List of created alerts
        """
        created_alerts = []

        # Check for out of stock
        out_of_stock = InventoryService.get_out_of_stock_medications()
        for medication in out_of_stock:
            alert, created = StockAlert.objects.get_or_create(
                medication=medication,
                alert_type='out_of_stock',
                is_resolved=False,
                defaults={
                    'severity': 'critical',
                    'message': f'{medication.name} is out of stock',
                    'current_stock': medication.stock_quantity,
                    'threshold_value': 0,
                }
            )
            if created:
                created_alerts.append(alert)

        # Check for low stock
        low_stock = InventoryService.get_low_stock_medications()
        for medication in low_stock:
            if medication.stock_quantity > 0:  # Exclude out of stock
                alert, created = StockAlert.objects.get_or_create(
                    medication=medication,
                    alert_type='low_stock',
                    is_resolved=False,
                    defaults={
                        'severity': 'warning',
                        'message': f'{medication.name} is low on stock ({medication.stock_quantity} units)',
                        'current_stock': medication.stock_quantity,
                        'threshold_value': medication.minimum_stock,
                    }
                )
                if created:
                    created_alerts.append(alert)

        # Check for expired medications
        expired = InventoryService.get_expired_medications()
        for medication in expired:
            alert, created = StockAlert.objects.get_or_create(
                medication=medication,
                alert_type='expired',
                is_resolved=False,
                defaults={
                    'severity': 'critical',
                    'message': f'{medication.name} has expired on {medication.expiry_date}',
                    'current_stock': medication.stock_quantity,
                    'threshold_value': None,
                }
            )
            if created:
                created_alerts.append(alert)

        # Check for near expiry (30 days)
        near_expiry = InventoryService.get_near_expiry_medications(days=30)
        for medication in near_expiry:
            alert, created = StockAlert.objects.get_or_create(
                medication=medication,
                alert_type='near_expiry',
                is_resolved=False,
                defaults={
                    'severity': 'warning',
                    'message': f'{medication.name} expires on {medication.expiry_date}',
                    'current_stock': medication.stock_quantity,
                    'threshold_value': None,
                }
            )
            if created:
                created_alerts.append(alert)

        return created_alerts

    @staticmethod
    def get_active_alerts():
        """Get all unresolved alerts."""
        return StockAlert.objects.filter(
            is_resolved=False
        ).select_related('medication').order_by('-severity', '-created_at')

    @staticmethod
    def get_alerts_by_type(alert_type):
        """Get alerts by type."""
        return StockAlert.objects.filter(
            alert_type=alert_type,
            is_resolved=False
        ).select_related('medication')

    @staticmethod
    def get_alerts_by_severity(severity):
        """Get alerts by severity."""
        return StockAlert.objects.filter(
            severity=severity,
            is_resolved=False
        ).select_related('medication')

    @staticmethod
    def resolve_alert(alert_id, user):
        """
        Resolve an alert.
        
        Args:
            alert_id: ID of the alert
            user: User resolving the alert
            
        Returns:
            StockAlert object
        """
        alert = StockAlert.objects.get(id=alert_id)
        alert.mark_resolved(user)
        return alert

    @staticmethod
    def auto_resolve_alerts_for_medication(medication_id):
        """
        Auto-resolve alerts for a medication when stock is replenished or 
        expired items are removed.
        
        Args:
            medication_id: ID of the medication
        """
        medication = Medication.objects.get(id=medication_id)
        
        # Resolve out of stock alerts if stock is added
        if medication.stock_quantity > 0:
            StockAlert.objects.filter(
                medication=medication,
                alert_type='out_of_stock',
                is_resolved=False
            ).update(is_resolved=True, resolved_at=timezone.now())

        # Resolve low stock alerts if stock is above minimum
        if medication.stock_quantity > medication.minimum_stock:
            StockAlert.objects.filter(
                medication=medication,
                alert_type='low_stock',
                is_resolved=False
            ).update(is_resolved=True, resolved_at=timezone.now())

        # Resolve expired alerts if medication is no longer active
        if not medication.is_active:
            StockAlert.objects.filter(
                medication=medication,
                alert_type__in=['expired', 'near_expiry'],
                is_resolved=False
            ).update(is_resolved=True, resolved_at=timezone.now())

    @staticmethod
    def get_alert_summary():
        """Get summary of active alerts."""
        total_alerts = StockAlert.objects.filter(is_resolved=False).count()
        critical_alerts = StockAlert.objects.filter(
            is_resolved=False,
            severity='critical'
        ).count()
        warning_alerts = StockAlert.objects.filter(
            is_resolved=False,
            severity='warning'
        ).count()
        info_alerts = StockAlert.objects.filter(
            is_resolved=False,
            severity='info'
        ).count()

        return {
            'total_alerts': total_alerts,
            'critical_alerts': critical_alerts,
            'warning_alerts': warning_alerts,
            'info_alerts': info_alerts,
        }
