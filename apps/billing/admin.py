"""
Admin configuration for billing models.
"""
from django.contrib import admin
from django.utils.html import format_html
from django.db.models import Sum
from .models import Invoice, InvoiceItem, Payment, InsuranceClaim, Expense, Receipt, Transaction


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    """Admin interface for Invoice model."""
    list_display = ['invoice_number', 'patient', 'invoice_date', 'due_date', 'status', 'total_amount', 'amount_paid', 'balance_due']
    list_filter = ['status', 'invoice_date', 'due_date']
    search_fields = ['invoice_number', 'patient__user__first_name', 'patient__user__last_name']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'invoice_date'
    ordering = ['-invoice_date']
    
    fieldsets = (
        ('Invoice Information', {
            'fields': ('invoice_number', 'patient', 'appointment', 'invoice_date', 'due_date', 'status')
        }),
        ('Financial Details', {
            'fields': ('subtotal', 'tax_amount', 'discount_amount', 'total_amount', 'amount_paid')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def balance_due(self, obj):
        return obj.total_amount - obj.amount_paid
    balance_due.short_description = 'Balance Due'


@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):
    """Admin interface for InvoiceItem model."""
    list_display = ['invoice', 'description', 'quantity', 'unit_price', 'total', 'item_type']
    list_filter = ['item_type', 'invoice__status']
    search_fields = ['description', 'invoice__invoice_number']
    readonly_fields = ['total']
    
    fieldsets = (
        ('Item Information', {
            'fields': ('invoice', 'description', 'quantity', 'unit_price', 'total', 'item_type', 'reference_id')
        }),
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin interface for Payment model."""
    list_display = ['payment_id', 'invoice', 'amount', 'payment_method', 'status', 'payment_date', 'received_by']
    list_filter = ['status', 'payment_method', 'payment_date']
    search_fields = ['payment_id', 'invoice__invoice_number', 'transaction_id']
    readonly_fields = ['payment_date', 'created_at', 'updated_at']
    date_hierarchy = 'payment_date'
    ordering = ['-payment_date']
    
    fieldsets = (
        ('Payment Information', {
            'fields': ('payment_id', 'invoice', 'amount', 'payment_method', 'status', 'transaction_id')
        }),
        ('Additional Information', {
            'fields': ('notes', 'received_by')
        }),
        ('Timestamps', {
            'fields': ('payment_date', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(InsuranceClaim)
class InsuranceClaimAdmin(admin.ModelAdmin):
    """Admin interface for InsuranceClaim model."""
    list_display = ['claim_number', 'invoice', 'patient', 'insurance_provider', 'claim_amount', 'approved_amount', 'status']
    list_filter = ['status', 'submitted_date', 'approved_date']
    search_fields = ['claim_number', 'insurance_number', 'insurance_provider']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'created_at'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Claim Information', {
            'fields': ('claim_number', 'invoice', 'patient', 'insurance_provider', 'insurance_number')
        }),
        ('Financial Details', {
            'fields': ('claim_amount', 'approved_amount', 'status')
        }),
        ('Dates', {
            'fields': ('submitted_date', 'approved_date')
        }),
        ('Additional Information', {
            'fields': ('rejection_reason', 'notes')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    """Admin interface for Expense model."""
    list_display = ['expense_number', 'expense_type', 'description', 'amount', 'vendor', 'status', 'expense_date']
    list_filter = ['status', 'expense_type', 'category', 'expense_date']
    search_fields = ['expense_number', 'description', 'vendor', 'invoice_reference']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'expense_date'
    ordering = ['-expense_date']
    
    fieldsets = (
        ('Expense Information', {
            'fields': ('expense_number', 'expense_type', 'description', 'amount', 'category', 'vendor', 'invoice_reference')
        }),
        ('Status', {
            'fields': ('status', 'expense_date', 'approved_by', 'approved_date')
        }),
        ('Additional Information', {
            'fields': ('notes',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_expenses', 'reject_expenses']
    
    def approve_expenses(self, request, queryset):
        from .services import BillingService
        count = 0
        for expense in queryset.filter(status='pending'):
            BillingService.approve_expense(expense, request.user)
            count += 1
        self.message_user(request, f'{count} expenses approved successfully.')
    approve_expenses.short_description = 'Approve selected expenses'
    
    def reject_expenses(self, request, queryset):
        count = queryset.filter(status='pending').update(status='rejected')
        self.message_user(request, f'{count} expenses rejected.')
    reject_expenses.short_description = 'Reject selected expenses'


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    """Admin interface for Receipt model."""
    list_display = ['receipt_number', 'payment', 'invoice', 'amount', 'payment_method', 'receipt_date', 'generated_by']
    list_filter = ['receipt_date', 'payment_method']
    search_fields = ['receipt_number', 'payment__payment_id', 'invoice__invoice_number']
    readonly_fields = ['receipt_date', 'created_at', 'updated_at']
    date_hierarchy = 'receipt_date'
    ordering = ['-receipt_date']
    
    fieldsets = (
        ('Receipt Information', {
            'fields': ('receipt_number', 'payment', 'invoice', 'amount', 'payment_method', 'received_from')
        }),
        ('Additional Information', {
            'fields': ('notes', 'generated_by')
        }),
        ('Timestamps', {
            'fields': ('receipt_date', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    """Admin interface for Transaction model."""
    list_display = ['transaction_number', 'transaction_type', 'amount', 'status', 'transaction_date', 'processed_by']
    list_filter = ['status', 'transaction_type', 'transaction_date']
    search_fields = ['transaction_number', 'reference_number', 'description']
    readonly_fields = ['transaction_date', 'created_at', 'updated_at']
    date_hierarchy = 'transaction_date'
    ordering = ['-transaction_date']
    
    fieldsets = (
        ('Transaction Information', {
            'fields': ('transaction_number', 'transaction_type', 'amount', 'status', 'reference_number', 'description')
        }),
        ('Related Records', {
            'fields': ('invoice', 'payment', 'expense')
        }),
        ('Additional Information', {
            'fields': ('processed_by', 'notes')
        }),
        ('Timestamps', {
            'fields': ('transaction_date', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
