from django.contrib.auth import get_user_model
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.generic import ListView, DetailView, TemplateView
from apps.appointments.models import Appointment
from apps.doctors.models import Department
from apps.patients.profile_utils import ensure_patient_profile
from .models import Page

User = get_user_model()


class HomePageView(TemplateView):
    """Home page view."""
    template_name = 'website/home.html'


class AboutView(TemplateView):
    """About page view."""
    template_name = 'website/about.html'


class DepartmentsView(TemplateView):
    """Departments page view."""
    template_name = 'website/departments.html'


class DoctorsView(TemplateView):
    """Doctors page view."""
    template_name = 'website/doctors.html'


class ServicesView(TemplateView):
    """Services page view."""
    template_name = 'website/services.html'


class BlogView(TemplateView):
    """Blog page view."""
    template_name = 'website/blog.html'


class ContactView(TemplateView):
    """Contact page view."""
    template_name = 'website/contact.html'


@method_decorator(ensure_csrf_cookie, name='dispatch')
class AppointmentView(TemplateView):
    """Appointment booking page view."""
    template_name = 'website/appointment.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        patient = None
        can_book = False

        if user.is_authenticated:
            if user.role == User.UserRole.PATIENT:
                patient = ensure_patient_profile(user)
                can_book = patient is not None
            elif user.role in (User.UserRole.ADMIN, User.UserRole.RECEPTIONIST):
                can_book = True

        context.update({
            'patient': patient,
            'can_book': can_book,
            'departments': Department.objects.filter(is_active=True).order_by('name'),
            'appointment_types': Appointment.TYPE_CHOICES,
        })
        return context


class SymptomCheckerView(TemplateView):
    """AI Symptom checker page view."""
    template_name = 'website/symptom_checker.html'


class PageDetailView(DetailView):
    """Page detail view."""
    model = Page
    template_name = 'website/page_detail.html'
    context_object_name = 'page'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
