from django.urls import path
from .views import (
    # Supplier Views
    SupplierListCreateView,
    SupplierDetailView,
    # Medication Views
    MedicationListCreateView,
    MedicationDetailView,
    # Prescription Views
    PrescriptionListCreateView,
    PrescriptionDetailView,
    # Inventory Transaction Views
    InventoryTransactionListView,
    InventoryTransactionDetailView,
    # Purchase Order Views
    PurchaseOrderListCreateView,
    PurchaseOrderDetailView,
    # Stock Alert Views
    StockAlertListView,
    StockAlertDetailView,
    # API Endpoints
    dispense_prescription,
    cancel_prescription,
    add_stock,
    adjust_stock,
    low_stock_medications,
    expired_medications,
    near_expiry_medications,
    out_of_stock_medications,
    stock_summary,
    create_purchase_order,
    receive_purchase_order,
    active_alerts,
    resolve_alert,
    check_and_create_alerts,
    alert_summary,
    dashboard_statistics,
    sales_report,
    monthly_sales_report,
    category_report,
    expiry_report,
    supplier_report,
    profitability_report,
    transaction_summary,
    prescription_statistics,
)
from .views_frontend import (
    pharmacy_dashboard,
    pharmacy_inventory,
    pharmacy_prescriptions,
    pharmacy_analytics,
)

app_name = 'pharmacy'

urlpatterns = [
    # Frontend Pages
    path('', pharmacy_dashboard, name='dashboard'),
    path('dashboard/', pharmacy_dashboard, name='dashboard_page'),
    path('inventory/', pharmacy_inventory, name='inventory'),
    path('prescriptions/', pharmacy_prescriptions, name='prescriptions'),
    path('analytics/', pharmacy_analytics, name='analytics'),
    
    # Supplier URLs
    path('api/suppliers/', SupplierListCreateView.as_view(), name='supplier_list'),
    path('api/suppliers/<int:pk>/', SupplierDetailView.as_view(), name='supplier_detail'),
    
    # Medication URLs
    path('api/medications/', MedicationListCreateView.as_view(), name='medication_list'),
    path('api/medications/<int:pk>/', MedicationDetailView.as_view(), name='medication_detail'),
    path('api/medications/low-stock/', low_stock_medications, name='low_stock_medications'),
    path('api/medications/expired/', expired_medications, name='expired_medications'),
    path('api/medications/near-expiry/', near_expiry_medications, name='near_expiry_medications'),
    path('api/medications/out-of-stock/', out_of_stock_medications, name='out_of_stock_medications'),
    
    # Prescription URLs
    path('api/prescriptions/', PrescriptionListCreateView.as_view(), name='prescription_list'),
    path('api/prescriptions/<int:pk>/', PrescriptionDetailView.as_view(), name='prescription_detail'),
    path('api/prescriptions/<str:prescription_id>/dispense/', dispense_prescription, name='dispense_prescription'),
    path('api/prescriptions/<str:prescription_id>/cancel/', cancel_prescription, name='cancel_prescription'),
    
    # Inventory Transaction URLs
    path('api/transactions/', InventoryTransactionListView.as_view(), name='transaction_list'),
    path('api/transactions/<int:pk>/', InventoryTransactionDetailView.as_view(), name='transaction_detail'),
    path('api/transactions/add-stock/', add_stock, name='add_stock'),
    path('api/transactions/adjust-stock/', adjust_stock, name='adjust_stock'),
    path('api/transactions/summary/', stock_summary, name='stock_summary'),
    
    # Purchase Order URLs
    path('api/purchase-orders/', PurchaseOrderListCreateView.as_view(), name='purchase_order_list'),
    path('api/purchase-orders/<int:pk>/', PurchaseOrderDetailView.as_view(), name='purchase_order_detail'),
    path('api/purchase-orders/create/', create_purchase_order, name='create_purchase_order'),
    path('api/purchase-orders/<int:order_id>/receive/', receive_purchase_order, name='receive_purchase_order'),
    
    # Stock Alert URLs
    path('api/alerts/', StockAlertListView.as_view(), name='alert_list'),
    path('api/alerts/<int:pk>/', StockAlertDetailView.as_view(), name='alert_detail'),
    path('api/alerts/active/', active_alerts, name='active_alerts'),
    path('api/alerts/<int:alert_id>/resolve/', resolve_alert, name='resolve_alert'),
    path('api/alerts/check/', check_and_create_alerts, name='check_alerts'),
    path('api/alerts/summary/', alert_summary, name='alert_summary'),
    
    # Analytics URLs
    path('api/analytics/dashboard/', dashboard_statistics, name='dashboard_statistics'),
    path('api/analytics/sales/', sales_report, name='sales_report'),
    path('api/analytics/monthly-sales/', monthly_sales_report, name='monthly_sales_report'),
    path('api/analytics/category/', category_report, name='category_report'),
    path('api/analytics/expiry/', expiry_report, name='expiry_report'),
    path('api/analytics/supplier/', supplier_report, name='supplier_report'),
    path('api/analytics/profitability/', profitability_report, name='profitability_report'),
    path('api/analytics/transactions/', transaction_summary, name='transaction_summary'),
    path('api/analytics/prescriptions/', prescription_statistics, name='prescription_statistics'),
]
