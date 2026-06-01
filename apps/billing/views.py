from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from django.utils import timezone
from django.http import HttpResponse
from django.shortcuts import render
from apps.authentication.permissions import CanCreateInvoice, IsAdminOrReceptionist
from apps.authentication.queryset_filters import filter_invoices_queryset
from .models import Invoice, InvoiceItem, Payment, InsuranceClaim, Expense, Receipt, Transaction
from .serializers import (
    InvoiceSerializer,
    InvoiceItemSerializer,
    PaymentSerializer,
    InsuranceClaimSerializer,
    ExpenseSerializer,
    ReceiptSerializer,
    TransactionSerializer
)
from .services import BillingService, PDFService, AnalyticsService


class BillingDashboardView:
    """View for billing dashboard."""
    
    @staticmethod
    def as_view():
        def view(request):
            return render(request, 'billing/billing_dashboard_minimal.html')
        return view


class InvoiceListCreateView(generics.ListCreateAPIView):
    """List and create invoices."""
    queryset = Invoice.objects.select_related('patient').prefetch_related('items').all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]
    filterset_fields = ['status', 'patient']
    search_fields = ['invoice_number']
    ordering_fields = ['invoice_date', 'total_amount']


    def get_queryset(self):
        return filter_invoices_queryset(self.request.user, super().get_queryset())


class InvoiceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an invoice."""
    queryset = Invoice.objects.select_related('patient').prefetch_related('items').all()
    serializer_class = InvoiceSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]

    def get_queryset(self):
        return filter_invoices_queryset(self.request.user, super().get_queryset())


class PaymentListCreateView(generics.ListCreateAPIView):
    """List and create payments."""
    queryset = Payment.objects.select_related('invoice', 'received_by').all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]
    filterset_fields = ['status', 'payment_method', 'invoice']
    ordering_fields = ['payment_date', 'amount']


class PaymentDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a payment."""
    queryset = Payment.objects.select_related('invoice', 'received_by').all()
    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]


class InsuranceClaimListCreateView(generics.ListCreateAPIView):
    """List and create insurance claims."""
    queryset = InsuranceClaim.objects.select_related('patient', 'invoice').all()
    serializer_class = InsuranceClaimSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]
    filterset_fields = ['status', 'insurance_provider']
    search_fields = ['claim_number', 'insurance_number']
    ordering_fields = ['created_at']


class InsuranceClaimDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an insurance claim."""
    queryset = InsuranceClaim.objects.select_related('patient', 'invoice').all()
    serializer_class = InsuranceClaimSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]


@api_view(['POST'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def process_payment(request, invoice_id):
    """Process a payment for an invoice."""
    try:
        invoice = Invoice.objects.get(id=invoice_id)
        amount = request.data.get('amount')
        payment_method = request.data.get('payment_method')
        
        if not amount or not payment_method:
            return Response(
                {'error': 'Amount and payment method are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        payment = BillingService.process_payment(
            invoice=invoice,
            amount=amount,
            payment_method=payment_method,
            user=request.user,
            transaction_id=request.data.get('transaction_id'),
            notes=request.data.get('notes')
        )
        
        return Response({
            'message': 'Payment processed successfully',
            'payment': PaymentSerializer(payment).data,
            'invoice': InvoiceSerializer(invoice).data
        })
    except Invoice.DoesNotExist:
        return Response(
            {'error': 'Invoice not found'},
            status=status.HTTP_404_NOT_FOUND
        )


class ExpenseListCreateView(generics.ListCreateAPIView):
    """List and create expenses."""
    queryset = Expense.objects.select_related('approved_by').all()
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]
    filterset_fields = ['status', 'expense_type', 'category']
    search_fields = ['expense_number', 'description', 'vendor']
    ordering_fields = ['expense_date', 'amount']


class ExpenseDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete an expense."""
    queryset = Expense.objects.select_related('approved_by').all()
    serializer_class = ExpenseSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]


class ReceiptListCreateView(generics.ListCreateAPIView):
    """List and create receipts."""
    queryset = Receipt.objects.select_related('payment', 'invoice', 'generated_by').all()
    serializer_class = ReceiptSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]
    filterset_fields = ['payment', 'invoice']
    search_fields = ['receipt_number']
    ordering_fields = ['receipt_date', 'amount']


class ReceiptDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a receipt."""
    queryset = Receipt.objects.select_related('payment', 'invoice', 'generated_by').all()
    serializer_class = ReceiptSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]


class TransactionListCreateView(generics.ListCreateAPIView):
    """List and create transactions."""
    queryset = Transaction.objects.select_related(
        'invoice', 'payment', 'expense', 'processed_by'
    ).all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]
    filterset_fields = ['transaction_type', 'status']
    search_fields = ['transaction_number', 'reference_number']
    ordering_fields = ['transaction_date', 'amount']


class TransactionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a transaction."""
    queryset = Transaction.objects.select_related(
        'invoice', 'payment', 'expense', 'processed_by'
    ).all()
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated, CanCreateInvoice]


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def download_invoice_pdf(request, invoice_id):
    """Download invoice as PDF or view inline."""
    try:
        invoice = Invoice.objects.get(id=invoice_id)
        inline = request.GET.get('inline') == 'true'
        pdf = PDFService.generate_invoice_pdf(invoice)
        
        if pdf:
            response = HttpResponse(content_type='application/pdf')
            disposition = 'inline' if inline else 'attachment'
            response['Content-Disposition'] = f'{disposition}; filename="invoice_{invoice.invoice_number}.pdf"'
            response.write(pdf)
            return response
            
        return HttpResponse('Error generating PDF', status=400)
    except Invoice.DoesNotExist:
        return Response(
            {'error': 'Invoice not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def download_receipt_pdf(request, receipt_id):
    """Download receipt as PDF."""
    try:
        receipt = Receipt.objects.get(id=receipt_id)
        return PDFService.download_receipt_pdf(receipt)
    except Receipt.DoesNotExist:
        return Response(
            {'error': 'Receipt not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['POST'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def generate_receipt(request, payment_id):
    """Generate a receipt for a payment."""
    try:
        payment = Payment.objects.get(id=payment_id)
        received_from = request.data.get('received_from')
        
        if not received_from:
            return Response(
                {'error': 'Received from field is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        receipt = BillingService.generate_receipt(
            payment=payment,
            received_from=received_from,
            user=request.user
        )
        
        return Response({
            'message': 'Receipt generated successfully',
            'receipt': ReceiptSerializer(receipt).data
        })
    except Payment.DoesNotExist:
        return Response(
            {'error': 'Payment not found'},
            status=status.HTTP_404_NOT_FOUND
        )


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def revenue_overview(request):
    """Get revenue overview for a date range."""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if not start_date or not end_date:
        return Response(
            {'error': 'start_date and end_date are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from datetime import datetime
    start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    data = AnalyticsService.get_revenue_overview(start_date, end_date)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def expense_overview(request):
    """Get expense overview for a date range."""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if not start_date or not end_date:
        return Response(
            {'error': 'start_date and end_date are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from datetime import datetime
    start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    data = AnalyticsService.get_expense_overview(start_date, end_date)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def profit_loss(request):
    """Get profit and loss statement for a date range."""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if not start_date or not end_date:
        return Response(
            {'error': 'start_date and end_date are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from datetime import datetime
    start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    data = AnalyticsService.get_profit_loss(start_date, end_date)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def monthly_revenue(request):
    """Get monthly revenue for a given year."""
    year = request.query_params.get('year')
    
    if not year:
        year = timezone.now().year
    else:
        year = int(year)
    
    data = AnalyticsService.get_monthly_revenue(year)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def monthly_expenses(request):
    """Get monthly expenses for a given year."""
    year = request.query_params.get('year')
    
    if not year:
        year = timezone.now().year
    else:
        year = int(year)
    
    data = AnalyticsService.get_monthly_expenses(year)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def outstanding_invoices(request):
    """Get outstanding invoices summary."""
    data = AnalyticsService.get_outstanding_invoices()
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def payment_trends(request):
    """Get payment trends for the last N days."""
    days = request.query_params.get('days', 30)
    days = int(days)
    
    data = AnalyticsService.get_payment_trends(days)
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated, CanCreateInvoice])
def collection_rate(request):
    """Get collection rate for a date range."""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    
    if not start_date or not end_date:
        return Response(
            {'error': 'start_date and end_date are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    from datetime import datetime
    start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    
    data = AnalyticsService.get_collection_rate(start_date, end_date)
    return Response(data)
