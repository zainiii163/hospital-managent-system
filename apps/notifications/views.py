from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.utils import timezone
from apps.authentication.permissions import IsAdminOrReceptionist, IsAdmin
from .models import Notification, NotificationTemplate, NotificationLog, NotificationPreference
from .serializers import (
    NotificationSerializer,
    NotificationTemplateSerializer,
    NotificationLogSerializer,
    NotificationPreferenceSerializer
)


class NotificationListView(generics.ListAPIView):
    """List notifications for the authenticated user."""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ['notification_type', 'status', 'priority']
    search_fields = ['title', 'message']
    ordering_fields = ['sent_at']

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


class NotificationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a notification."""
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)


class NotificationTemplateListCreateView(generics.ListCreateAPIView):
    """List and create notification templates."""
    queryset = NotificationTemplate.objects.all()
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['channel', 'is_active']
    search_fields = ['name', 'code']


class NotificationTemplateDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a notification template."""
    queryset = NotificationTemplate.objects.all()
    serializer_class = NotificationTemplateSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]


class NotificationLogListView(generics.ListAPIView):
    """List notification logs."""
    queryset = NotificationLog.objects.select_related('recipient', 'template').all()
    serializer_class = NotificationLogSerializer
    permission_classes = [IsAuthenticated, IsAdminOrReceptionist]
    filterset_fields = ['channel', 'status']
    ordering_fields = ['created_at']


class NotificationPreferenceDetailView(generics.RetrieveUpdateAPIView):
    """Retrieve or update notification preferences."""
    serializer_class = NotificationPreferenceSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        preference, created = NotificationPreference.objects.get_or_create(
            user=self.request.user
        )
        return preference


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_as_read(request, notification_id):
    """Mark a notification as read."""
    try:
        notification = Notification.objects.get(
            id=notification_id,
            recipient=request.user
        )
        notification.status = 'read'
        notification.read_at = timezone.now()
        notification.save()
        
        return Response({
            'message': 'Notification marked as read',
            'notification': NotificationSerializer(notification).data
        })
    except Notification.DoesNotExist:
        return Response(
            {'error': 'Notification not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_all_as_read(request):
    """Mark all notifications as read."""
    count = Notification.objects.filter(
        recipient=request.user,
        status='unread'
    ).update(
        status='read',
        read_at=timezone.now()
    )
    
    return Response({
        'message': f'{count} notifications marked as read'
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def unread_count(request):
    """Get count of unread notifications."""
    count = Notification.objects.filter(
        recipient=request.user,
        status='unread'
    ).count()
    
    return Response({'unread_count': count})
