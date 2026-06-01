"""
Management command to run the notification engine (use when Celery is not running).
"""
from django.core.management.base import BaseCommand

from apps.notifications.engine import NotificationEngine


class Command(BaseCommand):
    help = 'Run the smart notifications engine (appointment reminders, lab alerts, refills)'

    def handle(self, *args, **options):
        results = NotificationEngine.run_all()
        self.stdout.write(self.style.SUCCESS(f'Notification engine completed: {results}'))
