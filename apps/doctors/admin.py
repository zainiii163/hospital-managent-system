from django.contrib import admin
from .models import (
    Department, Specialization, Doctor, DoctorSchedule,
    DoctorAvailability, PatientNote, DoctorReport, DoctorProfileStats
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'floor', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['name']


@admin.register(Specialization)
class SpecializationAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'code', 'description']
    ordering = ['name']


@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ['doctor_id', 'user', 'department', 'license_number', 'status', 'rating', 'is_active']
    list_filter = ['status', 'is_active', 'department', 'specializations']
    search_fields = ['doctor_id', 'license_number', 'user__first_name', 'user__last_name', 'user__email']
    filter_horizontal = ['specializations']
    ordering = ['-rating', 'user__last_name']
    readonly_fields = ['rating', 'total_reviews', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'doctor_id', 'license_number', 'status')
        }),
        ('Professional Details', {
            'fields': ('department', 'specializations', 'qualification', 'experience_years')
        }),
        ('Availability & Fees', {
            'fields': ('available_from', 'available_to', 'consultation_fee')
        }),
        ('Additional Information', {
            'fields': ('bio', 'rating', 'total_reviews', 'is_active')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(DoctorSchedule)
class DoctorScheduleAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'day_of_week', 'start_time', 'end_time', 'is_available']
    list_filter = ['day_of_week', 'is_available']
    search_fields = ['doctor__user__first_name', 'doctor__user__last_name', 'doctor__doctor_id']
    ordering = ['doctor', 'day_of_week']


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'date', 'status', 'start_time', 'end_time', 'created_at']
    list_filter = ['status', 'date', 'created_at']
    search_fields = ['doctor__user__first_name', 'doctor__user__last_name', 'reason']
    ordering = ['date']
    date_hierarchy = 'date'


@admin.register(PatientNote)
class PatientNoteAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'patient', 'note_type', 'title', 'is_alert', 'created_at']
    list_filter = ['note_type', 'is_private', 'is_alert', 'created_at']
    search_fields = ['title', 'content', 'doctor__user__first_name', 'patient__user__first_name']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'


@admin.register(DoctorReport)
class DoctorReportAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'patient', 'report_type', 'title', 'report_date', 'is_confidential', 'created_at']
    list_filter = ['report_type', 'is_confidential', 'report_date', 'created_at']
    search_fields = ['title', 'description', 'doctor__user__first_name', 'patient__user__first_name']
    ordering = ['-report_date', '-created_at']
    date_hierarchy = 'report_date'
    readonly_fields = ['file_size', 'created_at']


@admin.register(DoctorProfileStats)
class DoctorProfileStatsAdmin(admin.ModelAdmin):
    list_display = ['doctor', 'total_patients', 'total_appointments', 'completed_appointments', 'average_rating', 'last_updated']
    list_filter = ['last_updated']
    search_fields = ['doctor__user__first_name', 'doctor__user__last_name', 'doctor__doctor_id']
    ordering = ['-last_updated']
    readonly_fields = ['last_updated']
