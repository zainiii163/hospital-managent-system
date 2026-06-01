"""
Seed all user roles, profiles, and sample hospital data for development/demo.
Run: python manage.py seed_hospital_data
"""
from datetime import date, time, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.contrib.auth import get_user_model
from django.db.utils import OperationalError
from django.utils import timezone

User = get_user_model()

TEST_USERS = [
    {
        'email': 'admin@hospital.com',
        'password': 'Admin123',
        'first_name': 'Admin',
        'last_name': 'User',
        'role': User.UserRole.ADMIN,
        'is_staff': True,
        'is_superuser': True,
    },
    {
        'email': 'doctor@hospital.com',
        'password': 'Doctor123',
        'first_name': 'Sarah',
        'last_name': 'Smith',
        'role': User.UserRole.DOCTOR,
    },
    {
        'email': 'patient@hospital.com',
        'password': 'Patient123',
        'first_name': 'John',
        'last_name': 'Doe',
        'role': User.UserRole.PATIENT,
        'date_of_birth': date(1985, 3, 15),
    },
    {
        'email': 'receptionist@hospital.com',
        'password': 'Reception123',
        'first_name': 'Jane',
        'last_name': 'Reception',
        'role': User.UserRole.RECEPTIONIST,
        'is_staff': True,
    },
    {
        'email': 'pharmacist@hospital.com',
        'password': 'Pharmacist123',
        'first_name': 'Mike',
        'last_name': 'Pharmacy',
        'role': User.UserRole.PHARMACIST,
        'is_staff': True,
    },
    {
        'email': 'labstaff@hospital.com',
        'password': 'LabStaff123',
        'first_name': 'Lisa',
        'last_name': 'Laboratory',
        'role': User.UserRole.LAB_STAFF,
        'is_staff': True,
    },
]


class Command(BaseCommand):
    help = 'Create all user roles with linked profiles and sample hospital data'

    def handle(self, *args, **options):
        self.stdout.write('Applying migrations...')
        try:
            call_command('migrate', verbosity=1, interactive=False)
        except Exception as exc:
            self.stdout.write(self.style.ERROR(
                f'Migration failed: {exc}\n'
                'If you see inconsistent migration history, delete db.sqlite3 and run migrate again.'
            ))
            return

        try:
            users = self._create_users()
            doctor = self._create_doctor_profile(users['doctor@hospital.com'])
            patient = self._create_patient_profile(users['patient@hospital.com'])
            appointment = self._create_appointments(doctor, patient)
            self._create_medical_records(doctor, patient, users['doctor@hospital.com'])
            self._create_pharmacy_data(doctor, patient, users['pharmacist@hospital.com'])
            self._create_laboratory_data(doctor, patient, appointment)
            self._create_billing_data(patient, appointment)

            self.stdout.write(self.style.SUCCESS('\nHospital data seeded successfully!\n'))
            self.stdout.write('Login credentials (all emails verified):')
            for entry in TEST_USERS:
                self.stdout.write(f"  {entry['role'].label}: {entry['email']} / {entry['password']}")
        except OperationalError as exc:
            self.stdout.write(self.style.ERROR(
                f'Database error: {exc}\n'
                'Delete db.sqlite3, then run: python manage.py migrate && python manage.py seed_hospital_data'
            ))

    def _create_users(self):
        users = {}
        for entry in TEST_USERS:
            defaults = {
                'username': entry['email'],
                'first_name': entry['first_name'],
                'last_name': entry['last_name'],
                'role': entry['role'],
                'is_email_verified': True,
                'is_staff': entry.get('is_staff', False),
                'is_superuser': entry.get('is_superuser', False),
            }
            if entry.get('date_of_birth'):
                defaults['date_of_birth'] = entry['date_of_birth']

            user, created = User.objects.get_or_create(email=entry['email'], defaults=defaults)
            if created:
                user.set_password(entry['password'])
                user.save()
                self.stdout.write(self.style.SUCCESS(f"Created {entry['role'].label}: {entry['email']}"))
            else:
                if not user.is_email_verified:
                    user.is_email_verified = True
                    user.save(update_fields=['is_email_verified'])
                self.stdout.write(self.style.WARNING(f"User exists: {entry['email']}"))
            users[entry['email']] = user
        return users

    def _create_doctor_profile(self, user):
        from apps.doctors.models import Department, Specialization, Doctor, DoctorSchedule, DoctorProfileStats

        dept, _ = Department.objects.get_or_create(
            code='GEN',
            defaults={
                'name': 'General Medicine',
                'description': 'General medicine and primary care',
                'floor': 2,
            },
        )
        spec, _ = Specialization.objects.get_or_create(
            code='IM',
            defaults={
                'name': 'Internal Medicine',
                'description': 'Diagnosis and treatment of adult diseases',
            },
        )

        doctor, created = Doctor.objects.get_or_create(
            user=user,
            defaults={
                'doctor_id': 'DOC001',
                'department': dept,
                'license_number': 'MED-LIC-2024-001',
                'qualification': 'MD, Internal Medicine',
                'experience_years': 12,
                'consultation_fee': Decimal('150.00'),
                'available_from': time(9, 0),
                'available_to': time(17, 0),
                'status': 'active',
                'bio': 'Board-certified internist specializing in chronic disease management.',
                'rating': 4.8,
                'total_reviews': 45,
            },
        )
        if created:
            doctor.specializations.add(spec)
            for day in ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']:
                DoctorSchedule.objects.get_or_create(
                    doctor=doctor,
                    day_of_week=day,
                    defaults={
                        'start_time': time(9, 0),
                        'end_time': time(17, 0),
                        'is_available': True,
                    },
                )
            DoctorProfileStats.objects.get_or_create(doctor=doctor)
            self.stdout.write(self.style.SUCCESS('Created doctor profile: Dr. Sarah Smith'))
        return doctor

    def _create_patient_profile(self, user):
        from apps.patients.models import Patient, VitalSigns, Allergy

        patient, created = Patient.objects.get_or_create(
            user=user,
            defaults={
                'patient_id': 'PAT001',
                'date_of_birth': date(1985, 3, 15),
                'gender': 'male',
                'blood_group': 'O+',
                'address': '123 Main Street, Springfield',
                'phone_number': '+1-555-0101',
                'emergency_contact_name': 'Jane Doe',
                'emergency_contact_phone': '+1-555-0102',
                'insurance_provider': 'BlueCross Health',
                'insurance_number': 'BC-987654321',
                'allergies_text': 'Penicillin',
                'chronic_conditions': 'Hypertension, Type 2 Diabetes',
            },
        )
        if created:
            Allergy.objects.create(
                patient=patient,
                allergen='Penicillin',
                severity='severe',
                reaction='Anaphylaxis risk',
                diagnosed_date=date(2010, 6, 1),
            )
            VitalSigns.objects.create(
                patient=patient,
                recorded_by=user,
                temperature=36.8,
                blood_pressure_systolic=130,
                blood_pressure_diastolic=85,
                heart_rate=78,
                respiratory_rate=16,
                oxygen_saturation=98.0,
                weight=82.5,
                height=175.0,
                notes='Routine checkup vitals',
            )
            self.stdout.write(self.style.SUCCESS('Created patient profile: John Doe (PAT001)'))
        return patient

    def _create_appointments(self, doctor, patient):
        from apps.appointments.models import Appointment
        import secrets

        tomorrow = timezone.now().replace(hour=10, minute=0, second=0, microsecond=0) + timedelta(days=1)
        appointment, created = Appointment.objects.get_or_create(
            appointment_id='APTSEED001',
            defaults={
                'patient': patient,
                'doctor': doctor,
                'appointment_date': tomorrow,
                'appointment_type': 'consultation',
                'status': 'scheduled',
                'reason': 'Follow-up for hypertension and diabetes management',
                'symptoms': 'Occasional headaches, mild fatigue',
                'notes': 'Bring recent lab results',
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS('Created sample appointment'))
        return appointment

    def _create_medical_records(self, doctor, patient, doctor_user):
        from apps.patients.models import MedicalRecord

        if MedicalRecord.objects.filter(patient=patient).exists():
            return

        MedicalRecord.objects.create(
            patient=patient,
            doctor=doctor_user,
            visit_date=timezone.now() - timedelta(days=30),
            chief_complaint='Elevated blood pressure readings at home',
            diagnosis='Essential hypertension, controlled Type 2 diabetes',
            symptoms='Headaches, occasional dizziness',
            treatment='Adjusted antihypertensive medication, lifestyle counseling',
            prescription='Lisinopril 10mg daily, Metformin 500mg twice daily',
            notes='Patient advised to monitor BP daily and reduce sodium intake',
            follow_up_date=date.today() + timedelta(days=14),
        )
        self.stdout.write(self.style.SUCCESS('Created medical records'))

    def _create_pharmacy_data(self, doctor, patient, pharmacist_user):
        from apps.pharmacy.models import Supplier, Medication, Prescription, PrescriptionItem

        supplier, _ = Supplier.objects.get_or_create(
            name='MedSupply Co.',
            defaults={
                'contact_person': 'Robert Supplier',
                'phone': '+1-555-0200',
                'email': 'orders@medsupply.com',
                'address': '456 Industrial Blvd',
            },
        )

        meds_data = [
            {
                'name': 'Lisinopril',
                'generic_name': 'Lisinopril',
                'category': 'tablet',
                'barcode': 'MED-LIS-10',
                'strength': '10mg',
                'stock_quantity': 500,
                'unit_price': Decimal('0.45'),
                'selling_price': Decimal('1.20'),
            },
            {
                'name': 'Metformin',
                'generic_name': 'Metformin HCl',
                'category': 'tablet',
                'barcode': 'MED-MET-500',
                'strength': '500mg',
                'stock_quantity': 800,
                'unit_price': Decimal('0.30'),
                'selling_price': Decimal('0.85'),
            },
            {
                'name': 'Amoxicillin',
                'generic_name': 'Amoxicillin',
                'category': 'capsule',
                'barcode': 'MED-AMX-250',
                'strength': '250mg',
                'stock_quantity': 200,
                'unit_price': Decimal('0.55'),
                'selling_price': Decimal('1.50'),
            },
        ]

        medications = []
        expiry = date.today() + timedelta(days=365)
        for data in meds_data:
            med, created = Medication.objects.get_or_create(
                barcode=data['barcode'],
                defaults={
                    **data,
                    'description': f"{data['name']} {data['strength']}",
                    'manufacturer': 'PharmaGen Inc.',
                    'supplier': supplier,
                    'expiry_date': expiry,
                    'batch_number': f"BATCH-{data['barcode'][-3:]}",
                    'minimum_stock': 50,
                    'reorder_quantity': 200,
                },
            )
            medications.append(med)

        if not Prescription.objects.filter(prescription_id='RXSEED001').exists():
            rx = Prescription.objects.create(
                prescription_id='RXSEED001',
                patient=patient,
                doctor=doctor,
                diagnosis='Hypertension and Type 2 Diabetes',
                status='pending',
                notes='Take medications as directed',
            )
            PrescriptionItem.objects.create(
                prescription=rx,
                medication=medications[0],
                dosage='10mg',
                frequency='Once daily',
                duration='30 days',
                quantity=30,
                unit_price=medications[0].selling_price,
                total_price=medications[0].selling_price * 30,
            )
            PrescriptionItem.objects.create(
                prescription=rx,
                medication=medications[1],
                dosage='500mg',
                frequency='Twice daily',
                duration='30 days',
                quantity=60,
                unit_price=medications[1].selling_price,
                total_price=medications[1].selling_price * 60,
            )
            self.stdout.write(self.style.SUCCESS('Created pharmacy inventory and prescriptions'))

    def _create_laboratory_data(self, doctor, patient, appointment):
        from apps.laboratory.models import LabTest, LabRequest, LabRequestItem

        tests_data = [
            {
                'code': 'CBC',
                'name': 'Complete Blood Count',
                'category': 'blood',
                'sample_type': 'Blood (EDTA)',
                'normal_range': 'WBC: 4.5-11.0 K/uL, RBC: 4.5-5.5 M/uL',
                'price': Decimal('45.00'),
            },
            {
                'code': 'HBA1C',
                'name': 'HbA1c (Glycated Hemoglobin)',
                'category': 'blood',
                'sample_type': 'Blood (EDTA)',
                'normal_range': '4.0-5.6%',
                'price': Decimal('35.00'),
            },
            {
                'code': 'LIPID',
                'name': 'Lipid Panel',
                'category': 'biochemistry',
                'sample_type': 'Blood (Serum)',
                'normal_range': 'Total Cholesterol: <200 mg/dL',
                'price': Decimal('55.00'),
            },
        ]

        tests = []
        for data in tests_data:
            test, _ = LabTest.objects.get_or_create(
                code=data['code'],
                defaults={
                    **data,
                    'description': data['name'],
                    'preparation_instructions': 'Fasting 8-12 hours recommended for lipid panel',
                },
            )
            tests.append(test)

        lab_request, created = LabRequest.objects.get_or_create(
            request_id='LABSEED001',
            defaults={
                'patient': patient,
                'doctor': doctor,
                'appointment': appointment,
                'priority': 'routine',
                'status': 'pending',
                'clinical_notes': 'Routine monitoring for diabetes and hypertension',
            },
        )
        if created or not lab_request.items.exists():
            for test in tests:
                LabRequestItem.objects.get_or_create(
                    lab_request=lab_request,
                    lab_test=test,
                )
            self.stdout.write(self.style.SUCCESS('Created laboratory tests and requests'))

    def _create_billing_data(self, patient, appointment):
        from apps.billing.models import Invoice, InvoiceItem

        if Invoice.objects.filter(invoice_number='INVSEED001').exists():
            return

        today = date.today()
        invoice = Invoice.objects.create(
            invoice_number='INVSEED001',
            patient=patient,
            appointment=appointment,
            invoice_date=today,
            due_date=today + timedelta(days=30),
            status='sent',
            subtotal=Decimal('230.00'),
            tax_amount=Decimal('23.00'),
            discount_amount=Decimal('0.00'),
            total_amount=Decimal('253.00'),
            amount_paid=Decimal('0.00'),
            notes='Consultation and lab tests',
        )
        InvoiceItem.objects.create(
            invoice=invoice,
            description='Doctor Consultation - Internal Medicine',
            quantity=1,
            unit_price=Decimal('150.00'),
            total=Decimal('150.00'),
            item_type='consultation',
        )
        InvoiceItem.objects.create(
            invoice=invoice,
            description='Laboratory Panel (CBC, HbA1c, Lipid)',
            quantity=1,
            unit_price=Decimal('80.00'),
            total=Decimal('80.00'),
            item_type='lab_test',
        )
        self.stdout.write(self.style.SUCCESS('Created billing invoice'))
