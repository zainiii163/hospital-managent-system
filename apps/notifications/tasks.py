"""
Celery tasks for the smart notifications engine.
"""
import logging

from celery import shared_task

logger = logging.getLogger('hospital')


@shared_task(name='notifications.run_notification_engine')
def run_notification_engine():
    """Run all notification engine jobs (reminders, lab alerts, refills)."""
    from .engine import NotificationEngine

    try:
        results = NotificationEngine.run_all()
        logger.info('Notification engine completed: %s', results)
        return results
    except Exception as exc:
        logger.exception('Notification engine failed: %s', exc)
        raise


@shared_task(name='notifications.send_appointment_reminders')
def send_appointment_reminders(hours_ahead=24):
    from .engine import NotificationEngine
    return NotificationEngine.send_appointment_reminders(hours_ahead=hours_ahead)


@shared_task(name='notifications.send_critical_lab_alerts')
def send_critical_lab_alerts():
    from .engine import NotificationEngine
    return NotificationEngine.send_critical_lab_alerts()


@shared_task(name='notifications.send_prescription_refill_alerts')
def send_prescription_refill_alerts(days_before=7):
    from .engine import NotificationEngine
    return NotificationEngine.send_prescription_refill_alerts(days_before=days_before)
