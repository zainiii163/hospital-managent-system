from django.urls import path
from .views import (
    NotificationListView,
    NotificationDetailView,
    NotificationTemplateListCreateView,
    NotificationTemplateDetailView,
    NotificationLogListView,
    NotificationPreferenceDetailView,
    mark_as_read,
    mark_all_as_read,
    unread_count
)

app_name = 'notifications'

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification_list'),
    path('<int:pk>/', NotificationDetailView.as_view(), name='notification_detail'),
    path('<int:notification_id>/read/', mark_as_read, name='mark_as_read'),
    path('mark-all-read/', mark_all_as_read, name='mark_all_read'),
    path('unread-count/', unread_count, name='unread_count'),
    path('templates/', NotificationTemplateListCreateView.as_view(), name='template_list'),
    path('templates/<int:pk>/', NotificationTemplateDetailView.as_view(), name='template_detail'),
    path('logs/', NotificationLogListView.as_view(), name='notification_logs'),
    path('preferences/', NotificationPreferenceDetailView.as_view(), name='preferences'),
]
