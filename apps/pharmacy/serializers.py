from rest_framework import serializers
from .models import (
    Medication, Prescription, PrescriptionItem, InventoryTransaction,
    Supplier, PurchaseOrder, PurchaseOrderItem, StockAlert
)


class SupplierSerializer(serializers.ModelSerializer):
    class Meta:
        model = Supplier
        fields = [
            'id', 'name', 'contact_person', 'phone', 'email',
            'address', 'tax_id', 'is_active', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MedicationSerializer(serializers.ModelSerializer):
    is_low_stock = serializers.ReadOnlyField()
    is_expired = serializers.ReadOnlyField()
    is_near_expiry = serializers.ReadOnlyField()
    stock_value = serializers.ReadOnlyField()
    potential_revenue = serializers.ReadOnlyField()
    profit_margin = serializers.ReadOnlyField()
    supplier_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Medication
        fields = [
            'id', 'name', 'generic_name', 'category', 'description',
            'manufacturer', 'supplier', 'supplier_name', 'barcode',
            'strength', 'unit', 'stock_quantity', 'minimum_stock',
            'reorder_quantity', 'unit_price', 'selling_price',
            'expiry_date', 'batch_number', 'storage_conditions',
            'storage_location', 'is_prescription_required',
            'is_controlled_substance', 'is_active', 'total_sales',
            'last_sale_date', 'is_low_stock', 'is_expired',
            'is_near_expiry', 'stock_value', 'potential_revenue',
            'profit_margin', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_supplier_name(self, obj):
        return obj.supplier.name if obj.supplier else None


class MedicationListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for medication lists."""
    is_low_stock = serializers.ReadOnlyField()
    is_expired = serializers.ReadOnlyField()
    supplier_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Medication
        fields = [
            'id', 'name', 'generic_name', 'category', 'barcode',
            'stock_quantity', 'minimum_stock', 'unit_price',
            'selling_price', 'expiry_date', 'is_active',
            'is_low_stock', 'is_expired', 'supplier_name'
        ]
    
    def get_supplier_name(self, obj):
        return obj.supplier.name if obj.supplier else None


class PrescriptionItemSerializer(serializers.ModelSerializer):
    medication_name = serializers.SerializerMethodField()
    medication_generic_name = serializers.SerializerMethodField()
    
    class Meta:
        model = PrescriptionItem
        fields = [
            'id', 'prescription', 'medication', 'medication_name',
            'medication_generic_name', 'dosage', 'frequency', 'duration',
            'quantity', 'unit_price', 'discount', 'total_price',
            'instructions', 'is_dispensed', 'dispensed_quantity',
            'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_medication_name(self, obj):
        return obj.medication.name
    
    def get_medication_generic_name(self, obj):
        return obj.medication.generic_name


class PrescriptionItemCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating prescription items."""
    class Meta:
        model = PrescriptionItem
        fields = [
            'medication', 'dosage', 'frequency', 'duration',
            'quantity', 'instructions', 'discount'
        ]


class PrescriptionSerializer(serializers.ModelSerializer):
    items = PrescriptionItemSerializer(many=True, read_only=True)
    patient_name = serializers.SerializerMethodField()
    doctor_name = serializers.SerializerMethodField()
    total_items = serializers.ReadOnlyField()
    dispensed_items_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Prescription
        fields = [
            'id', 'prescription_id', 'patient', 'patient_name',
            'doctor', 'doctor_name', 'appointment', 'diagnosis',
            'status', 'notes', 'dispensed_by', 'dispensed_at',
            'total_amount', 'discount_amount', 'paid_amount',
            'payment_status', 'items', 'total_items',
            'dispensed_items_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_patient_name(self, obj):
        return obj.patient.user.get_full_name()
    
    def get_doctor_name(self, obj):
        return obj.doctor.user.get_full_name() if obj.doctor else None


class PrescriptionCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating prescriptions with items."""
    items = PrescriptionItemCreateSerializer(many=True)
    
    class Meta:
        model = Prescription
        fields = [
            'patient', 'doctor', 'appointment', 'diagnosis',
            'notes', 'items'
        ]
    
    def create(self, validated_data):
        items_data = validated_data.pop('items')
        from .services import PrescriptionService
        
        prescription = PrescriptionService.create_prescription(
            patient_id=validated_data['patient'].id,
            doctor_id=validated_data['doctor'].id if validated_data.get('doctor') else None,
            items_data=[{
                'medication_id': item['medication'].id,
                'dosage': item['dosage'],
                'frequency': item['frequency'],
                'duration': item['duration'],
                'quantity': item['quantity'],
                'instructions': item.get('instructions', ''),
                'discount': item.get('discount', 0)
            } for item in items_data],
            appointment_id=validated_data.get('appointment').id if validated_data.get('appointment') else None,
            diagnosis=validated_data.get('diagnosis'),
            notes=validated_data.get('notes')
        )
        return prescription


class InventoryTransactionSerializer(serializers.ModelSerializer):
    medication_name = serializers.SerializerMethodField()
    performed_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = InventoryTransaction
        fields = [
            'id', 'medication', 'medication_name', 'transaction_type',
            'quantity', 'previous_stock', 'new_stock', 'unit_cost',
            'total_cost', 'reference_number', 'reference_type',
            'notes', 'performed_by', 'performed_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_medication_name(self, obj):
        return obj.medication.name
    
    def get_performed_by_name(self, obj):
        return obj.performed_by.get_full_name() if obj.performed_by else None


class PurchaseOrderItemSerializer(serializers.ModelSerializer):
    medication_name = serializers.SerializerMethodField()
    is_fully_received = serializers.ReadOnlyField()
    
    class Meta:
        model = PurchaseOrderItem
        fields = [
            'id', 'purchase_order', 'medication', 'medication_name',
            'quantity_ordered', 'quantity_received', 'unit_cost',
            'total_cost', 'batch_number', 'expiry_date', 'notes',
            'is_fully_received'
        ]
        read_only_fields = ['id']
    
    def get_medication_name(self, obj):
        return obj.medication.name


class PurchaseOrderSerializer(serializers.ModelSerializer):
    items = PurchaseOrderItemSerializer(many=True, read_only=True)
    supplier_name = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    approved_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = PurchaseOrder
        fields = [
            'id', 'order_number', 'supplier', 'supplier_name',
            'status', 'order_date', 'expected_delivery_date',
            'actual_delivery_date', 'subtotal', 'tax_amount',
            'discount_amount', 'total_amount', 'notes',
            'created_by', 'created_by_name', 'approved_by',
            'approved_by_name', 'items', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_supplier_name(self, obj):
        return obj.supplier.name
    
    def get_created_by_name(self, obj):
        return obj.created_by.get_full_name() if obj.created_by else None
    
    def get_approved_by_name(self, obj):
        return obj.approved_by.get_full_name() if obj.approved_by else None


class StockAlertSerializer(serializers.ModelSerializer):
    medication_name = serializers.SerializerMethodField()
    resolved_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = StockAlert
        fields = [
            'id', 'medication', 'medication_name', 'alert_type',
            'severity', 'message', 'current_stock', 'threshold_value',
            'is_resolved', 'resolved_at', 'resolved_by',
            'resolved_by_name', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_medication_name(self, obj):
        return obj.medication.name
    
    def get_resolved_by_name(self, obj):
        return obj.resolved_by.get_full_name() if obj.resolved_by else None


class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics."""
    total_medications = serializers.IntegerField()
    low_stock_count = serializers.IntegerField()
    out_of_stock_count = serializers.IntegerField()
    expired_count = serializers.IntegerField()
    near_expiry_count = serializers.IntegerField()
    total_inventory_value = serializers.DecimalField(max_digits=12, decimal_places=2)
    potential_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_prescriptions = serializers.IntegerField()
    pending_count = serializers.IntegerField()
    dispensed_count = serializers.IntegerField()
    cancelled_count = serializers.IntegerField()
    total_revenue = serializers.DecimalField(max_digits=12, decimal_places=2)
    total_alerts = serializers.IntegerField()
    critical_alerts = serializers.IntegerField()
    warning_alerts = serializers.IntegerField()
    info_alerts = serializers.IntegerField()
    today_sales = serializers.DecimalField(max_digits=12, decimal_places=2)
    month_sales = serializers.DecimalField(max_digits=12, decimal_places=2)
    top_selling_medications = serializers.ListField()
