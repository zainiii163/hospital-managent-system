from django.urls import path
from .views import (
    LabTestListCreateView,
    LabTestDetailView,
    LabRequestListCreateView,
    LabRequestDetailView,
    LabResultCreateView,
    LabResultUpdateView,
    collect_sample,
    verify_result
)
from .views_frontend import laboratory_dashboard, laboratory_requests_page, laboratory_tests_page

app_name = 'laboratory'

urlpatterns = [
    # Frontend
    path('', laboratory_dashboard, name='dashboard'),
    path('dashboard/', laboratory_dashboard, name='dashboard_page'),
    path('orders/', laboratory_requests_page, name='orders'),
    path('catalog/', laboratory_tests_page, name='catalog'),
    # API
    path('tests/', LabTestListCreateView.as_view(), name='lab_test_list'),
    path('tests/<int:pk>/', LabTestDetailView.as_view(), name='lab_test_detail'),
    path('requests/', LabRequestListCreateView.as_view(), name='lab_request_list'),
    path('requests/<int:pk>/', LabRequestDetailView.as_view(), name='lab_request_detail'),
    path('requests/<str:request_id>/collect-sample/', collect_sample, name='collect_sample'),
    path('results/', LabResultCreateView.as_view(), name='lab_result_create'),
    path('results/<int:pk>/', LabResultUpdateView.as_view(), name='lab_result_update'),
    path('results/<int:result_id>/verify/', verify_result, name='verify_result'),
]
