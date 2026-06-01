from django.core.management.base import BaseCommand

from apps.authentication.role_permissions import sync_role_groups


class Command(BaseCommand):
    help = 'Create/update Django Groups and permissions for all hospital roles'

    def handle(self, *args, **options):
        count = sync_role_groups()
        self.stdout.write(self.style.SUCCESS(f'Synced {count} role groups with permissions.'))
