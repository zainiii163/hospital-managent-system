from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    AppointmentListCreateView,
    AppointmentDetailView,
    AppointmentFeedbackCreateView,
    TimeSlotViewSet,
    QueueViewSet,
    AppointmentReminderViewSet,
    cancel_appointment,
    reschedule_appointment,
    ai_schedule_appointment,
)

app_name = 'appointments'

# Create router for ViewSets
router = DefaultRouter()
router.register(r'time-slots', TimeSlotViewSet, basename='timeslot')
router.register(r'queues', QueueViewSet, basename='queue')
router.register(r'reminders', AppointmentReminderViewSet, basename='reminder')

urlpatterns = [
    # API endpoints with ViewSets
    path('api/', include(router.urls)),
    
    # Legacy API endpoints
    path('appointments/', AppointmentListCreateView.as_view(), name='appointment_list'),
    path('appointments/<int:pk>/', AppointmentDetailView.as_view(), name='appointment_detail'),
    path('appointments/<str:appointment_id>/cancel/', cancel_appointment, name='cancel_appointment'),
    path('appointments/<str:appointment_id>/reschedule/', reschedule_appointment, name='reschedule_appointment'),
    path('ai-schedule/', ai_schedule_appointment, name='ai_schedule'),
    path('feedback/', AppointmentFeedbackCreateView.as_view(), name='create_feedback'),
]
