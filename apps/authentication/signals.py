"""Sync Django Groups when users are created or roles change."""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model

from .role_permissions import sync_user_group

User = get_user_model()


@receiver(post_save, sender=User)
def sync_user_role_group(sender, instance, created, **kwargs):
    sync_user_group(instance)
