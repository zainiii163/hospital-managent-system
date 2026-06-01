from django.contrib import admin
from django.utils.html import format_html
from django.utils import timezone
from django.db.models import Sum, F
from .models import (
    Supplier, Medication, Prescription, PrescriptionItem,
    InventoryTransaction, PurchaseOrder, PurchaseOrderItem, StockAlert
)


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ['name', 'contact_person', 'phone', 'email', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'contact_person', 'email', 'phone']
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'contact_person', 'phone', 'email')
        }),
        ('Additional Details', {
            'fields': ('address', 'tax_id', 'is_active', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display = ['name', 'generic_name', 'category', 'stock_quantity', 
                   'minimum_stock', 'unit_price', 'selling_price', 'expiry_date',
                   'is_active', 'stock_status']
    list_filter = ['category', 'is_prescription_required', 'is_controlled_substance',
                   'is_active', 'supplier']
    search_fields = ['name', 'generic_name', 'manufacturer', 'barcode']
    readonly_fields = ['created_at', 'updated_at', 'stock_value', 
                      'potential_revenue', 'profit_margin']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'generic_name', 'category', 'manufacturer', 'supplier')
        }),
        ('Pricing & Stock', {
            'fields': ('unit_price', 'selling_price', 'stock_quantity', 
                      'minimum_stock', 'reorder_quantity')
        }),
        ('Details', {
            'fields': ('barcode', 'strength', 'unit', 'batch_number', 'expiry_date',
                      'storage_conditions', 'storage_location')
        }),
        ('Flags', {
            'fields': ('is_prescription_required', 'is_controlled_substance', 'is_active')
        }),
        ('Analytics', {
            'fields': ('total_sales', 'last_sale_date', 'stock_value', 
                      'potential_revenue', 'profit_margin'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def stock_status(self, obj):
        if obj.is_expired:
            return format_html('<span style="color: red;">Expired</span>')
        elif obj.stock_quantity == 0:
            return format_html('<span style="color: red;">Out of Stock</span>')
        elif obj.is_low_stock:
            return format_html('<span style="color: orange;">Low Stock</span>')
        else:
            return format_html('<span style="color: green;">In Stock</span>')
    stock_status.short_description = 'Status'


class PrescriptionItemInline(admin.TabularInline):
    model = PrescriptionItem
    extra = 0
    readonly_fields = ['total_price']
    fields = ['medication', 'dosage', 'frequency', 'duration', 'quantity',
              'unit_price', 'discount', 'total_price', 'instructions', 'is_dispensed']


@admin.register(Prescription)
class PrescriptionAdmin(admin.ModelAdmin):
    list_display = ['prescription_id', 'patient', 'doctor', 'status', 
                   'total_amount', 'payment_status', 'dispensed_at', 'created_at']
    list_filter = ['status', 'payment_status', 'created_at', 'dispensed_at']
    search_fields = ['prescription_id', 'patient__user__first_name', 
                   'patient__user__last_name', 'doctor__user__first_name',
                   'doctor__user__last_name']
    readonly_fields = ['prescription_id', 'total_amount', 'dispensed_at', 
                      'created_at', 'updated_at']
    inlines = [PrescriptionItemInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('prescription_id', 'patient', 'doctor', 'appointment')
        }),
        ('Details', {
            'fields': ('diagnosis', 'status', 'notes')
        }),
        ('Payment', {
            'fields': ('total_amount', 'discount_amount', 'paid_amount', 'payment_status')
        }),
        ('Dispensing', {
            'fields': ('dispensed_by', 'dispensed_at')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(InventoryTransaction)
class InventoryTransactionAdmin(admin.ModelAdmin):
    list_display = ['transaction_type', 'medication', 'quantity', 
                   'previous_stock', 'new_stock', 'total_cost', 
                   'performed_by', 'created_at']
    list_filter = ['transaction_type', 'created_at']
    search_fields = ['medication__name', 'reference_number', 'performed_by__email']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Transaction Details', {
            'fields': ('medication', 'transaction_type', 'quantity',
                      'previous_stock', 'new_stock')
        }),
        ('Cost Information', {
            'fields': ('unit_cost', 'total_cost')
        }),
        ('Reference', {
            'fields': ('reference_number', 'reference_type', 'notes')
        }),
        ('Audit', {
            'fields': ('performed_by', 'created_at')
        }),
    )


class PurchaseOrderItemInline(admin.TabularInline):
    model = PurchaseOrderItem
    extra = 0
    readonly_fields = ['total_cost', 'is_fully_received']
    fields = ['medication', 'quantity_ordered', 'quantity_received', 'unit_cost',
              'total_cost', 'batch_number', 'expiry_date', 'is_fully_received']


@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(admin.ModelAdmin):
    list_display = ['order_number', 'supplier', 'status', 'total_amount',
                   'order_date', 'expected_delivery_date', 'created_by']
    list_filter = ['status', 'order_date', 'created_at']
    search_fields = ['order_number', 'supplier__name']
    readonly_fields = ['order_number', 'subtotal', 'tax_amount', 'total_amount',
                      'created_at', 'updated_at']
    inlines = [PurchaseOrderItemInline]
    fieldsets = (
        ('Basic Information', {
            'fields': ('order_number', 'supplier', 'status')
        }),
        ('Dates', {
            'fields': ('order_date', 'expected_delivery_date', 'actual_delivery_date')
        }),
        ('Financial', {
            'fields': ('subtotal', 'tax_amount', 'discount_amount', 'total_amount'),
            'classes': ('collapse',)
        }),
        ('Details', {
            'fields': ('notes',)
        }),
        ('Approval', {
            'fields': ('created_by', 'approved_by')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    actions = ['mark_as_approved', 'mark_as_ordered']

    def mark_as_approved(self, request, queryset):
        queryset.update(status='approved')
    mark_as_approved.short_description = 'Mark selected as approved'

    def mark_as_ordered(self, request, queryset):
        queryset.update(status='ordered')
    mark_as_ordered.short_description = 'Mark selected as ordered'


@admin.register(StockAlert)
class StockAlertAdmin(admin.ModelAdmin):
    list_display = ['alert_type', 'severity', 'medication', 'message',
                   'current_stock', 'is_resolved', 'created_at']
    list_filter = ['alert_type', 'severity', 'is_resolved', 'created_at']
    search_fields = ['medication__name', 'message']
    readonly_fields = ['created_at']
    fieldsets = (
        ('Alert Details', {
            'fields': ('medication', 'alert_type', 'severity', 'message')
        }),
        ('Stock Information', {
            'fields': ('current_stock', 'threshold_value')
        }),
        ('Resolution', {
            'fields': ('is_resolved', 'resolved_at', 'resolved_by')
        }),
        ('Timestamps', {
            'fields': ('created_at',)
        }),
    )

    actions = ['mark_as_resolved']

    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(
            is_resolved=True,
            resolved_at=timezone.now(),
            resolved_by=request.user
        )
        self.message_user(request, f'{updated} alerts marked as resolved.')
    mark_as_resolved.short_description = 'Mark selected as resolved'


# Customize admin site header
admin.site.site_header = 'Hospital Pharmacy Management'
admin.site.site_title = 'Pharmacy Admin'
admin.site.index_title = 'Pharmacy Administration'
