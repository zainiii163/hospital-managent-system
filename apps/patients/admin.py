from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Patient, MedicalRecord, VitalSigns, Allergy, EmergencyContact,
    MedicalReport, Prescription, PatientTimeline
)


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    """Admin interface for Patient model."""
    list_display = ['patient_id', 'user', 'gender', 'blood_group', 'phone_number', 'is_active', 'age', 'created_at']
    list_filter = ['gender', 'blood_group', 'is_active', 'created_at']
    search_fields = ['patient_id', 'user__first_name', 'user__last_name', 'user__email', 'phone_number']
    readonly_fields = ['patient_id', 'age', 'created_at', 'updated_at']
    fieldsets = (
        ('Patient Information', {
            'fields': ('user', 'patient_id', 'date_of_birth', 'age', 'gender', 'blood_group')
        }),
        ('Contact Information', {
            'fields': ('phone_number', 'address')
        }),
        ('Emergency Contact', {
            'fields': ('emergency_contact_name', 'emergency_contact_phone')
        }),
        ('Insurance', {
            'fields': ('insurance_provider', 'insurance_number')
        }),
        ('Medical Information', {
            'fields': ('allergies', 'chronic_conditions')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['activate_patients', 'deactivate_patients']
    
    def age(self, obj):
        return obj.age
    age.short_description = 'Age'
    
    def activate_patients(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} patient(s) activated successfully.')
    activate_patients.short_description = 'Activate selected patients'
    
    def deactivate_patients(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} patient(s) deactivated successfully.')
    deactivate_patients.short_description = 'Deactivate selected patients'


@admin.register(MedicalRecord)
class MedicalRecordAdmin(admin.ModelAdmin):
    """Admin interface for MedicalRecord model."""
    list_display = ['patient', 'doctor', 'visit_date', 'chief_complaint', 'diagnosis', 'created_at']
    list_filter = ['visit_date', 'created_at', 'doctor']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'diagnosis', 'chief_complaint']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'visit_date'
    fieldsets = (
        ('Visit Information', {
            'fields': ('patient', 'doctor', 'visit_date')
        }),
        ('Medical Details', {
            'fields': ('chief_complaint', 'symptoms', 'diagnosis', 'treatment')
        }),
        ('Additional Information', {
            'fields': ('prescription', 'notes', 'follow_up_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(VitalSigns)
class VitalSignsAdmin(admin.ModelAdmin):
    """Admin interface for VitalSigns model."""
    list_display = ['patient', 'recorded_at', 'temperature', 'blood_pressure', 'heart_rate', 'recorded_by']
    list_filter = ['recorded_at', 'recorded_by']
    search_fields = ['patient__user__first_name', 'patient__user__last_name']
    readonly_fields = ['recorded_at']
    date_hierarchy = 'recorded_at'
    
    def blood_pressure(self, obj):
        if obj.blood_pressure_systolic and obj.blood_pressure_diastolic:
            return f"{obj.blood_pressure_systolic}/{obj.blood_pressure_diastolic}"
        return "-"
    blood_pressure.short_description = 'Blood Pressure'


@admin.register(Allergy)
class AllergyAdmin(admin.ModelAdmin):
    """Admin interface for Allergy model."""
    list_display = ['patient', 'allergen', 'severity', 'is_active', 'diagnosed_date', 'created_at']
    list_filter = ['severity', 'is_active', 'diagnosed_date', 'created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'allergen', 'reaction']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['activate_allergies', 'deactivate_allergies']
    
    def activate_allergies(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} allergy(ies) activated successfully.')
    activate_allergies.short_description = 'Activate selected allergies'
    
    def deactivate_allergies(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} allergy(ies) deactivated successfully.')
    deactivate_allergies.short_description = 'Deactivate selected allergies'


@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):
    """Admin interface for EmergencyContact model."""
    list_display = ['patient', 'name', 'relationship', 'phone_number', 'is_primary', 'created_at']
    list_filter = ['relationship', 'is_primary', 'created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'name', 'phone_number', 'email']
    readonly_fields = ['created_at', 'updated_at']
    actions = ['set_as_primary']
    
    def set_as_primary(self, request, queryset):
        for contact in queryset:
            # Unset other primary contacts for the same patient
            EmergencyContact.objects.filter(patient=contact.patient, is_primary=True).update(is_primary=False)
            contact.is_primary = True
            contact.save()
        self.message_user(request, f'{queryset.count()} contact(s) set as primary.')
    set_as_primary.short_description = 'Set selected as primary contact'


@admin.register(MedicalReport)
class MedicalReportAdmin(admin.ModelAdmin):
    """Admin interface for MedicalReport model."""
    list_display = ['patient', 'title', 'report_type', 'report_date', 'is_confidential', 'file_size_display', 'uploaded_by', 'created_at']
    list_filter = ['report_type', 'is_confidential', 'report_date', 'created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'title', 'description']
    readonly_fields = ['file_size', 'file_url', 'created_at', 'updated_at']
    date_hierarchy = 'report_date'
    
    def file_size_display(self, obj):
        if obj.file_size:
            size_kb = obj.file_size / 1024
            if size_kb > 1024:
                return f"{size_kb / 1024:.2f} MB"
            return f"{size_kb:.2f} KB"
        return "-"
    file_size_display.short_description = 'File Size'
    
    def file_url(self, obj):
        if obj.file:
            return format_html('<a href="{}" target="_blank">View File</a>', obj.file.url)
        return "-"
    file_url.short_description = 'File'


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    """Admin interface for Prescription model."""
    list_display = ['patient', 'medication_name', 'dosage', 'frequency', 'is_active', 'start_date', 'end_date', 'doctor']
    list_filter = ['frequency', 'is_active', 'start_date', 'end_date', 'created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'medication_name', 'instructions']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'start_date'
    fieldsets = (
        ('Prescription Details', {
            'fields': ('patient', 'doctor', 'medical_record', 'medication_name', 'dosage')
        }),
        ('Dosage Information', {
            'fields': ('frequency', 'route', 'duration', 'quantity', 'refills')
        }),
        ('Instructions', {
            'fields': ('instructions',)
        }),
        ('Schedule', {
            'fields': ('is_active', 'start_date', 'end_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    actions = ['activate_prescriptions', 'deactivate_prescriptions']
    
    def activate_prescriptions(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} prescription(s) activated successfully.')
    activate_prescriptions.short_description = 'Activate selected prescriptions'
    
    def deactivate_prescriptions(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} prescription(s) deactivated successfully.')
    deactivate_prescriptions.short_description = 'Deactivate selected prescriptions'


@admin.register(PatientTimeline)
class PatientTimelineAdmin(admin.ModelAdmin):
    """Admin interface for PatientTimeline model."""
    list_display = ['patient', 'event_type', 'title', 'performed_by', 'timestamp', 'created_at']
    list_filter = ['event_type', 'timestamp', 'created_at']
    search_fields = ['patient__user__first_name', 'patient__user__last_name', 'title', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'timestamp'
    
    def has_add_permission(self, request):
        # Timeline events are created automatically by services
        return False
    
    def has_change_permission(self, request, obj=None):
        # Timeline events should not be manually edited
        return False
