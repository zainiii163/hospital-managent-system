from django.core.management.base import BaseCommand
from django.core.management import call_command


class Command(BaseCommand):
    help = 'Create all test users (alias for seed_hospital_data)'

    def handle(self, *args, **options):
        call_command('seed_hospital_data')
