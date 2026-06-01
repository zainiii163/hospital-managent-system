from django.urls import path
from .views import (
    HomePageView, AboutView, DepartmentsView, DoctorsView,
    ServicesView, BlogView, ContactView, AppointmentView,
    SymptomCheckerView, PageDetailView
)

app_name = 'website'

urlpatterns = [
    path('', HomePageView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('departments/', DepartmentsView.as_view(), name='departments'),
    path('doctors/', DoctorsView.as_view(), name='doctors'),
    path('services/', ServicesView.as_view(), name='services'),
    path('blog/', BlogView.as_view(), name='blog'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('appointment/', AppointmentView.as_view(), name='appointment'),
    path('symptom-checker/', SymptomCheckerView.as_view(), name='symptom_checker'),
    path('page/<slug:slug>/', PageDetailView.as_view(), name='page_detail'),
]
