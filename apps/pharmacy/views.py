from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.utils import timezone
from django.db.models import F
from apps.authentication.permissions import IsAdminOrPharmacist
from .models import (
    Medication, Prescription, PrescriptionItem, InventoryTransaction,
    Supplier, PurchaseOrder, PurchaseOrderItem, StockAlert
)
from .serializers import (
    MedicationSerializer, MedicationListSerializer,
    PrescriptionSerializer, PrescriptionCreateSerializer,
    PrescriptionItemSerializer, InventoryTransactionSerializer,
    SupplierSerializer, PurchaseOrderSerializer, StockAlertSerializer,
    DashboardStatsSerializer
)
from .services import (
    InventoryService, PrescriptionService, StockAlertService, AnalyticsService
)


# Supplier Views
class SupplierListCreateView(generics.ListCreateAPIView):
    """List and create suppliers."""
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filterset_fields = ['is_active']
    search_fields = ['name', 'contact_person', 'email']
    ordering_fields = ['name', 'created_at']


class SupplierDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a supplier."""
    queryset = Supplier.objects.all()
    serializer_class = SupplierSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]


# Medication Views
class MedicationListCreateView(generics.ListCreateAPIView):
    """List and create medications."""
    queryset = Medication.objects.select_related('supplier').all()
    serializer_class = MedicationSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filterset_fields = ['category', 'is_prescription_required', 'is_active', 'supplier']
    search_fields = ['name', 'generic_name', 'manufacturer', 'barcode']
    ordering_fields = ['name', 'stock_quantity', 'expiry_date']

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return MedicationListSerializer
        return MedicationSerializer


class MedicationDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a medication."""
    queryset = Medication.objects.select_related('supplier').all()
    serializer_class = MedicationSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]


# Prescription Views
class PrescriptionListCreateView(generics.ListCreateAPIView):
    """List and create prescriptions."""
    queryset = Prescription.objects.select_related('patient', 'doctor').prefetch_related('items').all()
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filterset_fields = ['status', 'patient', 'doctor', 'payment_status']
    search_fields = ['prescription_id', 'diagnosis']
    ordering_fields = ['created_at']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return PrescriptionCreateSerializer
        return PrescriptionSerializer


class PrescriptionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a prescription."""
    queryset = Prescription.objects.select_related('patient', 'doctor').prefetch_related('items').all()
    serializer_class = PrescriptionSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]


# Inventory Transaction Views
class InventoryTransactionListView(generics.ListCreateAPIView):
    """List and create inventory transactions."""
    queryset = InventoryTransaction.objects.select_related('medication', 'performed_by').all()
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filterset_fields = ['transaction_type', 'medication']
    ordering_fields = ['created_at']


class InventoryTransactionDetailView(generics.RetrieveAPIView):
    """Retrieve an inventory transaction."""
    queryset = InventoryTransaction.objects.select_related('medication', 'performed_by').all()
    serializer_class = InventoryTransactionSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]


# Purchase Order Views
class PurchaseOrderListCreateView(generics.ListCreateAPIView):
    """List and create purchase orders."""
    queryset = PurchaseOrder.objects.select_related('supplier', 'created_by', 'approved_by').prefetch_related('items').all()
    serializer_class = PurchaseOrderSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filterset_fields = ['status', 'supplier']
    search_fields = ['order_number']
    ordering_fields = ['order_date', 'created_at']


class PurchaseOrderDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a purchase order."""
    queryset = PurchaseOrder.objects.select_related('supplier', 'created_by', 'approved_by').prefetch_related('items').all()
    serializer_class = PurchaseOrderSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]


# Stock Alert Views
class StockAlertListView(generics.ListAPIView):
    """List stock alerts."""
    queryset = StockAlert.objects.select_related('medication', 'resolved_by').all()
    serializer_class = StockAlertSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]
    filterset_fields = ['alert_type', 'severity', 'is_resolved']
    ordering_fields = ['-created_at']


class StockAlertDetailView(generics.RetrieveAPIView):
    """Retrieve a stock alert."""
    queryset = StockAlert.objects.select_related('medication', 'resolved_by').all()
    serializer_class = StockAlertSerializer
    permission_classes = [IsAuthenticated, IsAdminOrPharmacist]


# API Endpoints for specific operations
@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def dispense_prescription(request, prescription_id):
    """Dispense a prescription."""
    try:
        prescription = PrescriptionService.dispense_prescription(
            prescription_id=prescription_id,
            performed_by=request.user
        )
        return Response({
            'message': 'Prescription dispensed successfully',
            'prescription': PrescriptionSerializer(prescription).data
        })
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Prescription.DoesNotExist:
        return Response(
            {'error': 'Prescription not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def cancel_prescription(request, prescription_id):
    """Cancel a prescription."""
    reason = request.data.get('reason', '')
    try:
        prescription = PrescriptionService.cancel_prescription(
            prescription_id=prescription_id,
            performed_by=request.user,
            reason=reason
        )
        return Response({
            'message': 'Prescription cancelled successfully',
            'prescription': PrescriptionSerializer(prescription).data
        })
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )
    except Prescription.DoesNotExist:
        return Response(
            {'error': 'Prescription not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def add_stock(request):
    """Add stock to medication."""
    try:
        transaction = InventoryService.add_stock(
            medication_id=request.data['medication_id'],
            quantity=request.data['quantity'],
            unit_cost=request.data['unit_cost'],
            reference_number=request.data.get('reference_number'),
            reference_type=request.data.get('reference_type'),
            performed_by=request.user,
            notes=request.data.get('notes')
        )
        return Response({
            'message': 'Stock added successfully',
            'transaction': InventoryTransactionSerializer(transaction).data
        })
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def adjust_stock(request):
    """Adjust medication stock."""
    try:
        transaction = InventoryService.adjust_stock(
            medication_id=request.data['medication_id'],
            quantity=request.data['quantity'],
            adjustment_type=request.data['adjustment_type'],
            performed_by=request.user,
            notes=request.data.get('notes')
        )
        return Response({
            'message': 'Stock adjusted successfully',
            'transaction': InventoryTransactionSerializer(transaction).data
        })
    except ValueError as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def low_stock_medications(request):
    """Get list of medications with low stock."""
    medications = InventoryService.get_low_stock_medications()
    serializer = MedicationListSerializer(medications, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def expired_medications(request):
    """Get list of expired medications."""
    medications = InventoryService.get_expired_medications()
    serializer = MedicationListSerializer(medications, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def near_expiry_medications(request):
    """Get list of medications near expiry."""
    days = request.GET.get('days', 30)
    medications = InventoryService.get_near_expiry_medications(days=int(days))
    serializer = MedicationListSerializer(medications, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def out_of_stock_medications(request):
    """Get list of out of stock medications."""
    medications = InventoryService.get_out_of_stock_medications()
    serializer = MedicationListSerializer(medications, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def stock_summary(request):
    """Get stock summary statistics."""
    summary = InventoryService.get_stock_summary()
    return Response(summary)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def create_purchase_order(request):
    """Create a new purchase order."""
    try:
        purchase_order = InventoryService.create_purchase_order(
            supplier_id=request.data['supplier_id'],
            items_data=request.data['items'],
            created_by=request.user,
            notes=request.data.get('notes')
        )
        return Response({
            'message': 'Purchase order created successfully',
            'purchase_order': PurchaseOrderSerializer(purchase_order).data
        })
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def receive_purchase_order(request, order_id):
    """Receive items from a purchase order."""
    try:
        purchase_order = InventoryService.receive_purchase_order(
            purchase_order_id=order_id,
            received_items_data=request.data['items'],
            performed_by=request.user
        )
        return Response({
            'message': 'Purchase order received successfully',
            'purchase_order': PurchaseOrderSerializer(purchase_order).data
        })
    except Exception as e:
        return Response(
            {'error': str(e)},
            status=status.HTTP_400_BAD_REQUEST
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def active_alerts(request):
    """Get all active stock alerts."""
    alerts = StockAlertService.get_active_alerts()
    serializer = StockAlertSerializer(alerts, many=True)
    return Response(serializer.data)


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def resolve_alert(request, alert_id):
    """Resolve a stock alert."""
    try:
        alert = StockAlertService.resolve_alert(alert_id, request.user)
        return Response({
            'message': 'Alert resolved successfully',
            'alert': StockAlertSerializer(alert).data
        })
    except StockAlert.DoesNotExist:
        return Response(
            {'error': 'Alert not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def check_and_create_alerts(request):
    """Check all medications and create alerts."""
    alerts = StockAlertService.check_and_create_alerts()
    serializer = StockAlertSerializer(alerts, many=True)
    return Response({
        'message': f'Created {len(alerts)} new alerts',
        'alerts': serializer.data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def alert_summary(request):
    """Get alert summary statistics."""
    summary = StockAlertService.get_alert_summary()
    return Response(summary)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def dashboard_statistics(request):
    """Get comprehensive dashboard statistics."""
    stats = AnalyticsService.get_dashboard_statistics()
    serializer = DashboardStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def sales_report(request):
    """Get sales report."""
    days = request.GET.get('days', 30)
    report = AnalyticsService.get_sales_report(days=int(days))
    return Response(report)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def monthly_sales_report(request):
    """Get monthly sales report."""
    year = request.GET.get('year')
    report = AnalyticsService.get_monthly_sales_report(year=int(year) if year else None)
    return Response(report)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def category_report(request):
    """Get category report."""
    report = AnalyticsService.get_category_report()
    return Response(report)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def expiry_report(request):
    """Get expiry report."""
    report = AnalyticsService.get_expiry_report()
    return Response(report)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def supplier_report(request):
    """Get supplier report."""
    report = AnalyticsService.get_supplier_report()
    return Response(report)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def profitability_report(request):
    """Get profitability report."""
    report = AnalyticsService.get_profitability_report()
    return Response(report)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def transaction_summary(request):
    """Get transaction summary."""
    days = request.GET.get('days', 30)
    summary = AnalyticsService.get_transaction_summary(days=int(days))
    return Response(summary)


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdminOrPharmacist])
def prescription_statistics(request):
    """Get prescription statistics."""
    stats = PrescriptionService.get_prescription_statistics()
    return Response(stats)
