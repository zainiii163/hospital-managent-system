from rest_framework import serializers
from .models import Invoice, InvoiceItem, Payment, InsuranceClaim, Expense, Receipt, Transaction


class InvoiceItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = InvoiceItem
        fields = [
            'id', 'invoice', 'description', 'quantity',
            'unit_price', 'total', 'item_type', 'reference_id'
        ]
        read_only_fields = ['id']


class InvoiceSerializer(serializers.ModelSerializer):
    items = InvoiceItemSerializer(many=True, read_only=True)
    patient_name = serializers.SerializerMethodField()
    balance_due = serializers.ReadOnlyField()
    
    class Meta:
        model = Invoice
        fields = [
            'id', 'invoice_number', 'patient', 'patient_name',
            'appointment', 'invoice_date', 'due_date', 'status',
            'subtotal', 'tax_amount', 'discount_amount',
            'total_amount', 'amount_paid', 'balance_due',
            'notes', 'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()


class PaymentSerializer(serializers.ModelSerializer):
    invoice_number = serializers.SerializerMethodField()
    received_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Payment
        fields = [
            'id', 'payment_id', 'invoice', 'invoice_number',
            'amount', 'payment_method', 'status',
            'transaction_id', 'payment_date', 'notes',
            'received_by', 'received_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'payment_date', 'created_at', 'updated_at']
    
    def get_invoice_number(self, obj):
        return obj.invoice.invoice_number
    
    def get_received_by_name(self, obj):
        return obj.received_by.get_full_name() if obj.received_by else None


class InsuranceClaimSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    invoice_number = serializers.SerializerMethodField()
    
    class Meta:
        model = InsuranceClaim
        fields = [
            'id', 'claim_number', 'invoice', 'invoice_number',
            'patient', 'patient_name', 'insurance_provider',
            'insurance_number', 'claim_amount', 'approved_amount',
            'status', 'submitted_date', 'approved_date',
            'rejection_reason', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_invoice_number(self, obj):
        return obj.invoice.invoice_number


class ExpenseSerializer(serializers.ModelSerializer):
    approved_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Expense
        fields = [
            'id', 'expense_number', 'expense_type', 'description',
            'amount', 'category', 'vendor', 'invoice_reference',
            'status', 'expense_date', 'approved_by', 'approved_by_name',
            'approved_date', 'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_approved_by_name(self, obj):
        return obj.approved_by.get_full_name() if obj.approved_by else None


class ReceiptSerializer(serializers.ModelSerializer):
    payment_id = serializers.SerializerMethodField()
    invoice_number = serializers.SerializerMethodField()
    generated_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Receipt
        fields = [
            'id', 'receipt_number', 'payment', 'payment_id',
            'invoice', 'invoice_number', 'receipt_date', 'amount',
            'payment_method', 'received_from', 'notes',
            'generated_by', 'generated_by_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'receipt_date', 'created_at', 'updated_at']
    
    def get_payment_id(self, obj):
        return obj.payment.payment_id
    
    def get_invoice_number(self, obj):
        return obj.invoice.invoice_number
    
    def get_generated_by_name(self, obj):
        return obj.generated_by.get_full_name() if obj.generated_by else None


class TransactionSerializer(serializers.ModelSerializer):
    invoice_number = serializers.SerializerMethodField()
    payment_id = serializers.SerializerMethodField()
    expense_number = serializers.SerializerMethodField()
    processed_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_number', 'transaction_type', 'amount',
            'transaction_date', 'status', 'reference_number',
            'description', 'invoice', 'invoice_number',
            'payment', 'payment_id', 'expense', 'expense_number',
            'processed_by', 'processed_by_name', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'transaction_date', 'created_at', 'updated_at']
    
    def get_invoice_number(self, obj):
        return obj.invoice.invoice_number if obj.invoice else None
    
    def get_payment_id(self, obj):
        return obj.payment.payment_id if obj.payment else None
    
    def get_expense_number(self, obj):
        return obj.expense.expense_number if obj.expense else None
    
    def get_processed_by_name(self, obj):
        return obj.processed_by.get_full_name() if obj.processed_by else None
