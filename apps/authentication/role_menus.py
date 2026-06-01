"""
Centralized role-based sidebar menu configuration.

Each role maps to a list of sections; each section contains menu items with
label, icon, href (path or Django url name), and optional active_pattern.
"""
from django.urls import reverse, NoReverseMatch


def _url(name, fallback='#'):
    """Resolve a url name safely."""
    try:
        return reverse(name)
    except NoReverseMatch:
        return fallback


ROLE_MENUS = {
    'admin': [
        {
            'section': 'Main Menu',
            'items': [
                {'label': 'Dashboard', 'icon': 'fas fa-th-large', 'url_name': 'dashboard:admin_dashboard'},
                {'label': 'Patients', 'icon': 'fas fa-users', 'url_name': 'dashboard:patients'},
                {'label': 'Doctors', 'icon': 'fas fa-user-md', 'url_name': 'dashboard:doctors'},
                {'label': 'Appointments', 'icon': 'fas fa-calendar-check', 'url_name': 'dashboard:appointments'},
                {'label': 'Revenue & Billing', 'icon': 'fas fa-chart-line', 'url_name': 'dashboard:billing'},
                {'label': 'Staff Management', 'icon': 'fas fa-user-shield', 'url_name': 'dashboard:staff_management'},
            ],
        },
        {
            'section': 'Modules',
            'items': [
                {'label': 'Pharmacy', 'icon': 'fas fa-pills', 'path': '/pharmacy/dashboard/'},
                {'label': 'Laboratory', 'icon': 'fas fa-flask', 'path': '/laboratory/'},
                {'label': 'Notifications', 'icon': 'fas fa-bell', 'url_name': 'dashboard:notifications', 'badge': 'unread_notifications'},
            ],
        },
        {
            'section': 'AI Services',
            'items': [
                {'label': 'AI Chatbot', 'icon': 'fas fa-robot', 'path': '/ai/chatbot/', 'active_pattern': 'chatbot'},
                {'label': 'Symptom Checker', 'icon': 'fas fa-stethoscope', 'path': '/ai/symptom-checker/', 'active_pattern': 'symptom-checker'},
                {'label': 'Medical Reports', 'icon': 'fas fa-file-medical-alt', 'path': '/ai/report-analyzer/', 'active_pattern': 'report-analyzer'},
                {'label': 'AI Usage Logs', 'icon': 'fas fa-robot', 'path': '/admin-dashboard/ai-logs/', 'active_pattern': 'ai-logs'},
            ],
        },
        {
            'section': 'System',
            'items': [
                {'label': 'Analytics', 'icon': 'fas fa-chart-bar', 'url_name': 'dashboard:analytics'},
                {'label': 'System Health', 'icon': 'fas fa-heartbeat', 'url_name': 'dashboard:system_health'},
                {'label': 'Activity Logs', 'icon': 'fas fa-history', 'url_name': 'dashboard:activity_logs'},
                {'label': 'Settings', 'icon': 'fas fa-cog', 'url_name': 'dashboard:settings'},
            ],
        },
    ],
    'doctor': [
        {
            'section': 'Doctor Portal',
            'items': [
                {'label': 'Dashboard', 'icon': 'fas fa-th-large', 'path': '/doctor/dashboard/', 'active_pattern': '/doctor/dashboard'},
                {'label': 'My Appointments', 'icon': 'fas fa-calendar-check', 'path': '/doctor/appointments/', 'active_pattern': '/doctor/appointments'},
                {'label': 'My Patients', 'icon': 'fas fa-users', 'path': '/doctor/patients/', 'active_pattern': '/doctor/patients'},
                {'label': 'Medical Records', 'icon': 'fas fa-file-medical', 'path': '/doctor/records/', 'active_pattern': '/doctor/records'},
                {'label': 'Prescriptions', 'icon': 'fas fa-prescription', 'path': '/doctor/prescriptions/', 'active_pattern': '/doctor/prescriptions'},
                {'label': 'Lab Requests', 'icon': 'fas fa-vial', 'path': '/doctor/lab-requests/', 'active_pattern': '/doctor/lab-requests'},
                {'label': 'Schedule / Availability', 'icon': 'fas fa-clock', 'path': '/doctor/schedule/', 'active_pattern': '/doctor/schedule'},
            ],
        },
        {
            'section': 'AI Assistant',
            'items': [
                {'label': 'AI Assistant', 'icon': 'fas fa-robot', 'path': '/ai/chatbot/', 'active_pattern': 'chatbot'},
                {'label': 'Diagnosis Helper', 'icon': 'fas fa-stethoscope', 'path': '/ai/report-analyzer/', 'active_pattern': 'report-analyzer'},
            ],
        },
    ],
    'patient': [
        {
            'section': 'Patient Portal',
            'items': [
                {'label': 'Dashboard', 'icon': 'fas fa-th-large', 'path': '/patient/dashboard/', 'active_pattern': '/patient/dashboard'},
                {'label': 'My Profile', 'icon': 'fas fa-user', 'path': '/patient/profile/', 'active_pattern': '/patient/profile'},
                {'label': 'My Appointments', 'icon': 'fas fa-calendar-check', 'path': '/patient/appointments/', 'active_pattern': '/patient/appointments'},
                {'label': 'Book Appointment', 'icon': 'fas fa-calendar-plus', 'url_name': 'website:appointment'},
                {'label': 'Medical History', 'icon': 'fas fa-file-medical', 'path': '/patient/reports/', 'active_pattern': '/patient/reports'},
                {'label': 'Lab Results', 'icon': 'fas fa-vial', 'path': '/patient/lab-results/', 'active_pattern': '/patient/lab-results'},
                {'label': 'Prescriptions', 'icon': 'fas fa-prescription', 'path': '/patient/prescriptions/', 'active_pattern': '/patient/prescriptions'},
                {'label': 'Billing & Payments', 'icon': 'fas fa-file-invoice-dollar', 'path': '/patient/billing/', 'active_pattern': '/patient/billing'},
            ],
        },
        {
            'section': 'Help',
            'items': [
                {'label': 'AI Symptom Checker', 'icon': 'fas fa-stethoscope', 'path': '/ai/symptom-checker/', 'active_pattern': 'symptom-checker'},
            ],
        },
    ],
    'receptionist': [
        {
            'section': 'Reception',
            'items': [
                {'label': 'Dashboard', 'icon': 'fas fa-th-large', 'path': '/admin-dashboard/receptionist/', 'active_pattern': '/admin-dashboard/receptionist'},
                {'label': 'Patient Registration', 'icon': 'fas fa-user-plus', 'path': '/admin-dashboard/patient-registration/', 'active_pattern': '/admin-dashboard/patient-registration'},
                {'label': 'Appointment Booking', 'icon': 'fas fa-calendar-plus', 'url_name': 'website:appointment'},
                {'label': 'Appointment Queue', 'icon': 'fas fa-calendar-check', 'path': '/admin-dashboard/appointments/', 'active_pattern': '/admin-dashboard/appointments'},
                {'label': 'Patient Lookup', 'icon': 'fas fa-search', 'path': '/admin-dashboard/patient-lookup/', 'active_pattern': '/admin-dashboard/patient-lookup'},
                {'label': 'Billing (Create)', 'icon': 'fas fa-file-invoice-dollar', 'path': '/admin-dashboard/billing/', 'active_pattern': '/admin-dashboard/billing'},
                {'label': 'Notifications', 'icon': 'fas fa-bell', 'path': '/admin-dashboard/notifications/', 'active_pattern': '/admin-dashboard/notifications', 'badge': 'unread_notifications'},
            ],
        },
    ],
    'pharmacist': [
        {
            'section': 'Pharmacy',
            'items': [
                {'label': 'Dashboard', 'icon': 'fas fa-th-large', 'path': '/pharmacy/dashboard/', 'active_pattern': '/pharmacy/dashboard'},
                {'label': 'Pharmacy Inventory', 'icon': 'fas fa-boxes', 'path': '/pharmacy/inventory/', 'active_pattern': '/pharmacy/inventory'},
                {'label': 'Drug Stock Management', 'icon': 'fas fa-pills', 'path': '/pharmacy/inventory/', 'active_pattern': '/pharmacy/inventory'},
                {'label': 'Prescription Fulfillment', 'icon': 'fas fa-prescription', 'path': '/pharmacy/prescriptions/', 'active_pattern': '/pharmacy/prescriptions'},
                {'label': 'Expiry Alerts', 'icon': 'fas fa-exclamation-triangle', 'path': '/pharmacy/analytics/', 'active_pattern': '/pharmacy/analytics'},
                {'label': 'Supplier Management', 'icon': 'fas fa-truck', 'path': '/pharmacy/inventory/', 'active_pattern': '/pharmacy/inventory'},
            ],
        },
    ],
    'lab_staff': [
        {
            'section': 'Laboratory',
            'items': [
                {'label': 'Dashboard', 'icon': 'fas fa-flask', 'path': '/laboratory/', 'active_pattern': '/laboratory/'},
                {'label': 'Test Orders', 'icon': 'fas fa-vial', 'path': '/laboratory/orders/', 'active_pattern': '/laboratory/orders'},
                {'label': 'Sample Collection', 'icon': 'fas fa-syringe', 'path': '/laboratory/orders/', 'active_pattern': '/laboratory/orders'},
                {'label': 'Upload Lab Results', 'icon': 'fas fa-upload', 'path': '/laboratory/orders/', 'active_pattern': '/laboratory/orders'},
                {'label': 'Test Catalog', 'icon': 'fas fa-microscope', 'path': '/laboratory/catalog/', 'active_pattern': '/laboratory/catalog'},
                {'label': 'Pending Reports', 'icon': 'fas fa-clock', 'path': '/laboratory/orders/', 'active_pattern': '/laboratory/orders'},
            ],
        },
    ],
}


def get_menu_for_role(role):
    """Return resolved menu sections for a role."""
    sections = ROLE_MENUS.get(role, ROLE_MENUS.get('patient', []))
    resolved = []
    for section in sections:
        items = []
        for item in section['items']:
            href = item.get('path')
            if not href and item.get('url_name'):
                href = _url(item['url_name'])
            # Ensure href is set
            if not href:
                href = '#'
            items.append({**item, 'href': href})
        resolved.append({'section': section['section'], 'items': items})
    return resolved
