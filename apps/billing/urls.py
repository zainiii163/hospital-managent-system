from django.urls import path
from .views import (
    InvoiceListCreateView,
    InvoiceDetailView,
    PaymentListCreateView,
    PaymentDetailView,
    InsuranceClaimListCreateView,
    InsuranceClaimDetailView,
    ExpenseListCreateView,
    ExpenseDetailView,
    ReceiptListCreateView,
    ReceiptDetailView,
    TransactionListCreateView,
    TransactionDetailView,
    process_payment,
    download_invoice_pdf,
    download_receipt_pdf,
    generate_receipt,
    revenue_overview,
    expense_overview,
    profit_loss,
    monthly_revenue,
    monthly_expenses,
    outstanding_invoices,
    payment_trends,
    collection_rate
)

app_name = 'billing'

urlpatterns = [
    # Invoice endpoints
    path('invoices/', InvoiceListCreateView.as_view(), name='invoice_list'),
    path('invoices/<int:pk>/', InvoiceDetailView.as_view(), name='invoice_detail'),
    path('invoices/<int:invoice_id>/pay/', process_payment, name='process_payment'),
    path('invoices/<int:invoice_id>/download-pdf/', download_invoice_pdf, name='download_invoice_pdf'),
    
    # Payment endpoints
    path('payments/', PaymentListCreateView.as_view(), name='payment_list'),
    path('payments/<int:pk>/', PaymentDetailView.as_view(), name='payment_detail'),
    path('payments/<int:payment_id>/generate-receipt/', generate_receipt, name='generate_receipt'),
    
    # Insurance claim endpoints
    path('insurance-claims/', InsuranceClaimListCreateView.as_view(), name='insurance_claim_list'),
    path('insurance-claims/<int:pk>/', InsuranceClaimDetailView.as_view(), name='insurance_claim_detail'),
    
    # Expense endpoints
    path('expenses/', ExpenseListCreateView.as_view(), name='expense_list'),
    path('expenses/<int:pk>/', ExpenseDetailView.as_view(), name='expense_detail'),
    
    # Receipt endpoints
    path('receipts/', ReceiptListCreateView.as_view(), name='receipt_list'),
    path('receipts/<int:pk>/', ReceiptDetailView.as_view(), name='receipt_detail'),
    path('receipts/<int:receipt_id>/download-pdf/', download_receipt_pdf, name='download_receipt_pdf'),
    
    # Transaction endpoints
    path('transactions/', TransactionListCreateView.as_view(), name='transaction_list'),
    path('transactions/<int:pk>/', TransactionDetailView.as_view(), name='transaction_detail'),
    
    # Analytics endpoints
    path('analytics/revenue/', revenue_overview, name='revenue_overview'),
    path('analytics/expenses/', expense_overview, name='expense_overview'),
    path('analytics/profit-loss/', profit_loss, name='profit_loss'),
    path('analytics/monthly-revenue/', monthly_revenue, name='monthly_revenue'),
    path('analytics/monthly-expenses/', monthly_expenses, name='monthly_expenses'),
    path('analytics/outstanding/', outstanding_invoices, name='outstanding_invoices'),
    path('analytics/payment-trends/', payment_trends, name='payment_trends'),
    path('analytics/collection-rate/', collection_rate, name='collection_rate'),
]
