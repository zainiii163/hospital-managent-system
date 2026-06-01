from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from .models import Appointment, AppointmentFeedback, TimeSlot, Queue, AppointmentReminder


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    """Admin interface for Appointment model."""
    list_display = [
        'appointment_id',
        'patient_name',
        'doctor_name',
        'appointment_date',
        'appointment_type',
        'status',
        'is_paid',
        'created_at'
    ]
    list_filter = ['status', 'appointment_type', 'is_paid', 'appointment_date']
    search_fields = ['appointment_id', 'patient__user__first_name', 'patient__user__last_name',
                     'doctor__user__first_name', 'doctor__user__last_name', 'reason']
    date_hierarchy = 'appointment_date'
    readonly_fields = ['appointment_id', 'created_at', 'updated_at', 'cancelled_at']
    ordering = ['-appointment_date']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('appointment_id', 'patient', 'doctor', 'appointment_date', 'appointment_type')
        }),
        ('Status & Payment', {
            'fields': ('status', 'is_paid')
        }),
        ('Details', {
            'fields': ('reason', 'symptoms', 'notes')
        }),
        ('Cancellation', {
            'fields': ('cancellation_reason', 'cancelled_at'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_confirmed', 'mark_as_completed', 'mark_as_cancelled']
    
    def patient_name(self, obj):
        return obj.patient.user.get_full_name()
    patient_name.short_description = 'Patient'
    
    def doctor_name(self, obj):
        return f"Dr. {obj.doctor.user.get_full_name()}"
    doctor_name.short_description = 'Doctor'
    
    def mark_as_confirmed(self, request, queryset):
        updated = queryset.update(status='confirmed')
        self.message_user(request, f'{updated} appointment(s) marked as confirmed.')
    mark_as_confirmed.short_description = 'Mark selected as confirmed'
    
    def mark_as_completed(self, request, queryset):
        updated = queryset.update(status='completed')
        self.message_user(request, f'{updated} appointment(s) marked as completed.')
    mark_as_completed.short_description = 'Mark selected as completed'
    
    def mark_as_cancelled(self, request, queryset):
        updated = queryset.update(status='cancelled', cancelled_at=timezone.now())
        self.message_user(request, f'{updated} appointment(s) marked as cancelled.')
    mark_as_cancelled.short_description = 'Mark selected as cancelled'


@admin.register(AppointmentFeedback)
class AppointmentFeedbackAdmin(admin.ModelAdmin):
    """Admin interface for AppointmentFeedback model."""
    list_display = ['appointment', 'rating', 'would_recommend', 'created_at']
    list_filter = ['rating', 'would_recommend', 'created_at']
    search_fields = ['appointment__appointment_id', 'comments']
    readonly_fields = ['created_at']
    ordering = ['-created_at']


@admin.register(TimeSlot)
class TimeSlotAdmin(admin.ModelAdmin):
    """Admin interface for TimeSlot model."""
    list_display = [
        'slot_id',
        'doctor_name',
        'date',
        'time_range',
        'duration_minutes',
        'status',
        'is_emergency_slot',
        'is_available_display'
    ]
    list_filter = ['status', 'is_emergency_slot', 'date']
    search_fields = ['slot_id', 'doctor__user__first_name', 'doctor__user__last_name']
    date_hierarchy = 'date'
    readonly_fields = ['slot_id', 'is_available_display', 'is_past_display', 'created_at', 'updated_at']
    ordering = ['date', 'start_time']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('slot_id', 'doctor', 'date', 'start_time', 'end_time', 'duration_minutes')
        }),
        ('Status', {
            'fields': ('status', 'is_emergency_slot', 'priority_level')
        }),
        ('Appointment', {
            'fields': ('appointment',)
        }),
        ('Properties', {
            'fields': ('is_available_display', 'is_past_display'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_available', 'mark_as_blocked', 'mark_as_emergency']
    
    def doctor_name(self, obj):
        return f"Dr. {obj.doctor.user.get_full_name()}"
    doctor_name.short_description = 'Doctor'
    
    def time_range(self, obj):
        return f"{obj.start_time} - {obj.end_time}"
    time_range.short_description = 'Time'
    
    def is_available_display(self, obj):
        available = obj.is_available
        color = 'green' if available else 'red'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            'Available' if available else 'Not Available'
        )
    is_available_display.short_description = 'Is Available'
    
    def is_past_display(self, obj):
        is_past = obj.is_past
        color = 'red' if is_past else 'green'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color,
            'Past' if is_past else 'Future'
        )
    is_past_display.short_description = 'Is Past'
    
    def mark_as_available(self, request, queryset):
        updated = queryset.update(status='available', appointment=None)
        self.message_user(request, f'{updated} time slot(s) marked as available.')
    mark_as_available.short_description = 'Mark selected as available'
    
    def mark_as_blocked(self, request, queryset):
        updated = queryset.update(status='blocked')
        self.message_user(request, f'{updated} time slot(s) marked as blocked.')
    mark_as_blocked.short_description = 'Mark selected as blocked'
    
    def mark_as_emergency(self, request, queryset):
        updated = queryset.update(status='emergency', is_emergency_slot=True)
        self.message_user(request, f'{updated} time slot(s) marked as emergency.')
    mark_as_emergency.short_description = 'Mark selected as emergency'


@admin.register(Queue)
class QueueAdmin(admin.ModelAdmin):
    """Admin interface for Queue model."""
    list_display = [
        'queue_id',
        'queue_number',
        'patient_name',
        'doctor_name',
        'priority_badge',
        'status',
        'estimated_wait_time',
        'actual_wait_time',
        'created_at'
    ]
    list_filter = ['priority', 'status', 'created_at']
    search_fields = ['queue_id', 'appointment__appointment_id',
                     'appointment__patient__user__first_name', 'appointment__patient__user__last_name']
    date_hierarchy = 'created_at'
    readonly_fields = ['queue_id', 'wait_duration', 'consultation_duration', 'created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('queue_id', 'appointment', 'queue_number', 'priority', 'status')
        }),
        ('Wait Times', {
            'fields': ('estimated_wait_time', 'actual_wait_time', 'wait_duration')
        }),
        ('Consultation Timing', {
            'fields': ('called_at', 'consultation_started_at', 'consultation_ended_at', 'consultation_duration')
        }),
        ('Notes', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['call_patient', 'start_consultation', 'complete_consultation']
    
    def patient_name(self, obj):
        return obj.appointment.patient.user.get_full_name()
    patient_name.short_description = 'Patient'
    
    def doctor_name(self, obj):
        return f"Dr. {obj.appointment.doctor.user.get_full_name()}"
    doctor_name.short_description = 'Doctor'
    
    def priority_badge(self, obj):
        colors = {
            'emergency': 'red',
            'high': 'orange',
            'normal': 'green',
            'low': 'gray'
        }
        color = colors.get(obj.priority, 'gray')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 10px; font-size: 11px;">{}</span>',
            color,
            obj.priority.upper()
        )
    priority_badge.short_description = 'Priority'
    
    def call_patient(self, request, queryset):
        from .services import QueueService
        count = 0
        for queue in queryset.filter(status='waiting'):
            try:
                QueueService.call_next_patient(queue.appointment.doctor)
                count += 1
            except Exception as e:
                self.message_user(request, f'Error calling patient: {str(e)}', level='ERROR')
        self.message_user(request, f'{count} patient(s) called.')
    call_patient.short_description = 'Call selected patients'
    
    def start_consultation(self, request, queryset):
        from .services import QueueService
        count = 0
        for queue in queryset.filter(status='called'):
            try:
                QueueService.start_consultation(queue)
                count += 1
            except Exception as e:
                self.message_user(request, f'Error starting consultation: {str(e)}', level='ERROR')
        self.message_user(request, f'{count} consultation(s) started.')
    start_consultation.short_description = 'Start consultation for selected'
    
    def complete_consultation(self, request, queryset):
        from .services import QueueService
        count = 0
        for queue in queryset.filter(status='in_consultation'):
            try:
                QueueService.complete_consultation(queue)
                count += 1
            except Exception as e:
                self.message_user(request, f'Error completing consultation: {str(e)}', level='ERROR')
        self.message_user(request, f'{count} consultation(s) completed.')
    complete_consultation.short_description = 'Complete consultation for selected'


@admin.register(AppointmentReminder)
class AppointmentReminderAdmin(admin.ModelAdmin):
    """Admin interface for AppointmentReminder model."""
    list_display = [
        'reminder_id',
        'appointment',
        'reminder_type',
        'scheduled_at',
        'sent_at',
        'status',
        'recipient',
        'retry_count',
        'created_at'
    ]
    list_filter = ['reminder_type', 'status', 'scheduled_at']
    search_fields = ['reminder_id', 'appointment__appointment_id', 'recipient', 'message']
    date_hierarchy = 'scheduled_at'
    readonly_fields = ['reminder_id', 'created_at']
    ordering = ['-scheduled_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('reminder_id', 'appointment', 'reminder_type', 'recipient')
        }),
        ('Timing', {
            'fields': ('scheduled_at', 'sent_at')
        }),
        ('Status', {
            'fields': ('status', 'retry_count')
        }),
        ('Message', {
            'fields': ('message', 'error_message')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['send_reminders', 'mark_as_sent', 'mark_as_failed']
    
    def send_reminders(self, request, queryset):
        from .services import ReminderService
        sent = 0
        failed = 0
        for reminder in queryset.filter(status='pending'):
            success, _ = ReminderService.send_reminder(reminder)
            if success:
                sent += 1
            else:
                failed += 1
        self.message_user(request, f'{sent} reminder(s) sent, {failed} failed.')
    send_reminders.short_description = 'Send selected reminders'
    
    def mark_as_sent(self, request, queryset):
        count = queryset.filter(status='pending').update(status='sent', sent_at=timezone.now())
        self.message_user(request, f'{count} reminder(s) marked as sent.')
    mark_as_sent.short_description = 'Mark selected as sent'
    
    def mark_as_failed(self, request, queryset):
        count = queryset.filter(status='pending').update(status='failed')
        self.message_user(request, f'{count} reminder(s) marked as failed.')
    mark_as_failed.short_description = 'Mark selected as failed'


# Customize admin site header and title
admin.site.site_header = 'Hospital Management System'
admin.site.site_title = 'Hospital Admin'
admin.site.index_title = 'Welcome to Hospital Management System Admin'
