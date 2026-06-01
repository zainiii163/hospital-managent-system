# Hospital Management System - Complete Implementation Documentation

## Table of Contents
1. [System Overview](#system-overview)
2. [Installed Dependencies](#installed-dependencies)
3. [Implemented Applications](#implemented-applications)
4. [Data Models and Relationships](#data-models-and-relationships)
5. [Functionality by Module](#functionality-by-module)
6. [API Endpoints](#api-endpoints)
7. [Frontend Pages](#frontend-pages)
8. [Security Features](#security-features)
9. [AI Services Integration](#ai-services-integration)
10. [Background Tasks](#background-tasks)

---

## System Overview

The Hospital Management System is a production-grade, scalable healthcare platform built with Django 5.x, PostgreSQL, and AI integration. It provides comprehensive functionality for managing hospital operations including patient care, appointments, pharmacy, laboratory, billing, and AI-powered medical services.

### Technology Stack
- **Backend Framework**: Django 5.0.1
- **API Framework**: Django REST Framework 3.14.0
- **Database**: PostgreSQL 15+ (SQLite for development)
- **Caching**: Redis 5.0.1
- **Task Queue**: Celery 5.3.6
- **AI/ML**: OpenAI 1.10.0, LangChain 0.1.4, Transformers 4.36.2
- **OCR**: Tesseract OCR 0.3.10, pdf2image 1.17.0
- **Frontend**: Bootstrap 5 with Django templates
- **Authentication**: JWT with djangorestframework-simplejwt 5.3.1

---

## Installed Dependencies

### Core Django
- Django==5.0.1
- djangorestframework==3.14.0
- django-cors-headers==4.3.1
- django-filter==23.5
- django-environ==0.11.2

### Authentication & Security
- djangorestframework-simplejwt==5.3.1
- django-allauth==0.60.1
- dj-rest-auth==5.0.2
- django-ratelimit==4.1.0
- django-axes==6.4.0
- django-secure==1.0.0
- cryptography==41.0.7
- pyotp==2.9.0 (2FA)
- qrcode[pil]==7.4.2

### Database
- psycopg2-binary==2.9.9 (PostgreSQL adapter)
- django-db-geventpool==4.0.8 (Connection pooling)

### Caching & Task Queue
- django-redis==5.4.0
- redis==5.0.1
- hiredis==2.2.3
- celery==5.3.6
- django-celery-beat==2.5.0
- django-celery-results==2.5.1

### API Documentation
- drf-spectacular==0.27.0
- drf-yasg==1.21.7

### Monitoring & Logging
- django-prometheus==2.3.1
- sentry-sdk==1.39.2
- structlog==24.1.0

### Utilities
- python-dateutil==2.8.2
- pytz==2023.3.post1
- phonenumbers==8.13.27
- python-dotenv==1.0.0

### Validation
- marshmallow==3.20.1
- pydantic==2.5.3
- email-validator==2.1.0

### File Storage & Processing
- Pillow==10.2.0
- django-storages==1.14.2
- boto3==1.34.23 (AWS S3)
- reportlab==4.0.7 (PDF generation)
- weasyprint==60.1 (HTML to PDF)
- python-docx==1.1.0 (Word documents)

### Data Processing
- pandas==2.1.4
- numpy==1.26.3

### AI/ML
- openai==1.10.0
- langchain==0.1.4
- transformers==4.36.2
- torch==2.1.2
- scikit-learn==1.4.0

### OCR & Document Processing
- pytesseract==0.3.10
- pdf2image==1.17.0
- PyPDF2==3.0.1

### API Clients
- httpx==0.26.0
- requests==2.31.0

### Frontend
- django-bootstrap5==23.4
- django-widget-tweaks==1.5.0

### Testing
- pytest==7.4.4
- pytest-django==4.7.0
- pytest-cov==4.1.0
- factory-boy==3.3.0
- faker==22.2.0

### Code Quality
- black==24.1.1
- flake8==7.0.0
- isort==5.13.2
- pylint==3.0.3
- mypy==1.8.0

### Production Server
- gunicorn==21.2.0
- gevent==23.9.1
- whitenoise==6.6.0

### Monitoring
- newrelic==9.4.0

---

## Implemented Applications

The system consists of 13 Django applications:

1. **authentication** - User management, RBAC, 2FA, audit logs
2. **patients** - Patient records, medical history, vitals, prescriptions
3. **doctors** - Doctor profiles, schedules, specializations
4. **appointments** - Appointment booking, queue management, AI scheduling
5. **pharmacy** - Medication inventory, prescriptions, purchase orders
6. **laboratory** - Lab tests, requests, results
7. **billing** - Invoices, payments, insurance claims, expenses
8. **ai_services** - AI-powered symptom checker, report analysis, chatbot
9. **notifications** - Email, SMS, in-app notifications
10. **analytics** - Reports, dashboards, metrics
11. **dashboard** - User dashboards, activity logs, system health
12. **website** - Public website, CMS, blog, testimonials
13. **core** - Shared utilities, middleware, exceptions

---

## Data Models and Relationships

### Authentication Module

#### Models:
- **User** (extends AbstractUser)
  - Fields: email, phone_number, role, date_of_birth, profile_picture
  - Security: failed_login_attempts, is_locked, locked_until, last_login_ip
  - Tokens: email_verification_token, password_reset_token, totp_secret
  - 2FA: is_2fa_enabled, totp_secret
  - Relationships: One-to-One with UserProfile, One-to-Many with UserSession, UserDevice, AuditLog

- **UserProfile**
  - Fields: gender, address, city, state, postal_code, country
  - Emergency: emergency_contact_name, emergency_contact_phone
  - Medical: blood_group, allergies, medical_conditions
  - Relationship: One-to-One with User

- **UserSession**
  - Fields: session_token, ip_address, user_agent, device_type, browser, os
  - Tracking: location, is_active, expires_at, last_activity
  - Relationship: Many-to-One with User

- **UserDevice**
  - Fields: device_id, device_name, device_type, browser, os
  - Security: is_trusted, last_used, first_seen
  - Relationship: Many-to-One with User

- **AuditLog**
  - Fields: action, ip_address, user_agent, details, status, error_message
  - Actions: LOGIN, LOGOUT, PASSWORD_CHANGE, PROFILE_UPDATE, ROLE_CHANGE, etc.
  - Relationship: Many-to-One with User

### Patients Module

#### Models:
- **Patient**
  - Fields: patient_id, date_of_birth, gender, blood_group, address, phone_number
  - Emergency: emergency_contact_name, emergency_contact_phone
  - Insurance: insurance_provider, insurance_number
  - Medical: allergies_text, chronic_conditions
  - Relationship: One-to-One with User, One-to-Many with MedicalRecord, VitalSigns, Allergy, EmergencyContact, MedicalReport, Prescription, PatientTimeline

- **MedicalRecord**
  - Fields: visit_date, chief_complaint, diagnosis, symptoms, treatment, prescription
  - Follow-up: follow_up_date, notes
  - Relationships: Many-to-One with Patient, Many-to-One with User (doctor), One-to-Many with Prescription

- **VitalSigns**
  - Fields: temperature, blood_pressure_systolic, blood_pressure_diastolic
  - Additional: heart_rate, respiratory_rate, oxygen_saturation, weight, height
  - Relationships: Many-to-One with Patient, Many-to-One with User (recorded_by)

- **Allergy**
  - Fields: allergen, severity, reaction, diagnosed_date, is_active
  - Severity: mild, moderate, severe, life_threatening
  - Relationship: Many-to-One with Patient

- **EmergencyContact**
  - Fields: name, relationship, phone_number, secondary_phone, email, address
  - Relationship: Many-to-One with Patient

- **MedicalReport**
  - Fields: report_type, title, description, file, file_size, report_date
  - Types: lab_result, radiology, pathology, cardiology, discharge_summary
  - Security: is_confidential
  - Relationships: Many-to-One with Patient, Many-to-One with User (uploaded_by)

- **Prescription**
  - Fields: medication_name, dosage, frequency, route, duration, quantity
  - Refills: refills, instructions, is_active, start_date, end_date
  - Relationships: Many-to-One with Patient, Many-to-One with MedicalRecord, Many-to-One with User (doctor)

- **PatientTimeline**
  - Fields: event_type, title, description, related_record_id, related_record_type
  - Events: registration, appointment, medical_record, prescription, lab_test, etc.
  - Metadata: JSON field for additional data
  - Relationships: Many-to-One with Patient, Many-to-One with User (performed_by)

### Doctors Module

#### Models:
- **Department**
  - Fields: name, code, description, floor, is_active
  - Relationship: One-to-Many with Doctor

- **Specialization**
  - Fields: name, code, description, is_active
  - Relationship: Many-to-Many with Doctor

- **Doctor**
  - Fields: doctor_id, license_number, qualification, experience_years
  - Schedule: consultation_fee, available_from, available_to
  - Performance: rating, total_reviews, status
  - Relationships: One-to-One with User, Many-to-One with Department, Many-to-Many with Specialization, One-to-Many with DoctorSchedule, DoctorAvailability, PatientNote, DoctorReport, DoctorProfileStats

- **DoctorSchedule**
  - Fields: day_of_week, start_time, end_time, is_available
  - Days: monday through sunday
  - Relationship: Many-to-One with Doctor

- **DoctorAvailability**
  - Fields: date, start_time, end_time, status, reason
  - Status: available, unavailable, emergency_only
  - Relationship: Many-to-One with Doctor

- **PatientNote**
  - Fields: note_type, title, content, is_private, is_alert
  - Types: general, diagnosis, treatment, follow_up, alert
  - Relationships: Many-to-One with Doctor, Many-to-One with Patient

- **DoctorReport**
  - Fields: report_type, title, description, file, file_size, report_date
  - Types: lab_result, imaging, consultation, discharge, referral
  - Relationships: Many-to-One with Doctor, Many-to-One with Patient

- **DoctorProfileStats**
  - Fields: total_patients, total_appointments, completed_appointments
  - Performance: cancelled_appointments, average_rating, total_reviews
  - Activity: total_prescriptions, total_reports
  - Relationship: One-to-One with Doctor

### Appointments Module

#### Models:
- **Appointment**
  - Fields: appointment_id, appointment_date, appointment_type, status
  - Details: reason, symptoms, notes, is_paid
  - Cancellation: cancellation_reason, cancelled_at
  - Types: consultation, follow_up, emergency, surgery, lab_test, checkup
  - Status: scheduled, confirmed, in_progress, completed, cancelled, no_show
  - Relationships: Many-to-One with Patient, Many-to-One with Doctor, One-to-One with AppointmentFeedback, One-to-One with Queue, One-to-Many with AppointmentReminder

- **AppointmentFeedback**
  - Fields: rating, comments, would_recommend
  - Rating: 1-5 scale
  - Relationship: One-to-One with Appointment

- **TimeSlot**
  - Fields: slot_id, date, start_time, end_time, duration_minutes, status
  - Priority: is_emergency_slot, priority_level
  - Status: available, booked, blocked, emergency
  - Relationships: Many-to-One with Doctor, One-to-One with Appointment

- **Queue**
  - Fields: queue_id, queue_number, priority, status
  - Timing: estimated_wait_time, actual_wait_time, called_at, consultation_started_at, consultation_ended_at
  - Priority: low, normal, high, emergency
  - Status: waiting, called, in_consultation, completed, skipped, cancelled
  - Relationship: One-to-One with Appointment

- **AppointmentReminder**
  - Fields: reminder_type, scheduled_at, sent_at, status, recipient, message
  - Types: email, sms, push, whatsapp
  - Status: pending, sent, delivered, failed
  - Relationship: Many-to-One with Appointment

### Pharmacy Module

#### Models:
- **Supplier**
  - Fields: name, contact_person, phone, email, address, tax_id
  - Relationship: One-to-Many with Medication

- **Medication**
  - Fields: name, generic_name, category, description, manufacturer
  - Inventory: stock_quantity, minimum_stock, reorder_quantity
  - Pricing: unit_price, selling_price
  - Details: barcode, strength, unit, expiry_date, batch_number
  - Storage: storage_conditions, storage_location
  - Flags: is_prescription_required, is_controlled_substance
  - Sales: total_sales, last_sale_date
  - Properties: is_low_stock, is_expired, is_near_expiry, stock_value, potential_revenue, profit_margin
  - Relationships: Many-to-One with Supplier, One-to-Many with PrescriptionItem, InventoryTransaction, PurchaseOrderItem, StockAlert

- **Prescription**
  - Fields: prescription_id, diagnosis, status, notes
  - Payment: total_amount, discount_amount, paid_amount, payment_status
  - Dispensing: dispensed_by, dispensed_at
  - Relationships: Many-to-One with Patient, Many-to-One with Doctor, Many-to-One with Appointment, One-to-Many with PrescriptionItem

- **PrescriptionItem**
  - Fields: dosage, frequency, duration, quantity, unit_price
  - Pricing: discount, total_price
  - Instructions: instructions, is_dispensed, dispensed_quantity
  - Relationships: Many-to-One with Prescription, Many-to-One with Medication

- **InventoryTransaction**
  - Fields: transaction_type, quantity, previous_stock, new_stock
  - Cost: unit_cost, total_cost
  - Reference: reference_number, reference_type
  - Types: purchase, sale, return, adjustment, expiry, damage, transfer
  - Relationships: Many-to-One with Medication, Many-to-One with User (performed_by)

- **PurchaseOrder**
  - Fields: order_number, status, order_date, expected_delivery_date
  - Financial: subtotal, tax_amount, discount_amount, total_amount
  - Approval: created_by, approved_by
  - Status: draft, submitted, approved, ordered, received, cancelled
  - Relationships: Many-to-One with Supplier, Many-to-One with User (created_by), Many-to-One with User (approved_by), One-to-Many with PurchaseOrderItem

- **PurchaseOrderItem**
  - Fields: quantity_ordered, quantity_received, unit_cost, total_cost
  - Details: batch_number, expiry_date
  - Relationships: Many-to-One with PurchaseOrder, Many-to-One with Medication

- **StockAlert**
  - Fields: alert_type, severity, message, current_stock, threshold_value
  - Types: low_stock, out_of_stock, near_expiry, expired
  - Severity: info, warning, critical
  - Resolution: is_resolved, resolved_at, resolved_by
  - Relationships: Many-to-One with Medication, Many-to-One with User (resolved_by)

### Laboratory Module

#### Models:
- **LabTest**
  - Fields: name, code, category, description, sample_type
  - Details: normal_range, price, preparation_instructions
  - Categories: blood, urine, imaging, pathology, microbiology, biochemistry
  - Relationship: One-to-Many with LabRequestItem

- **LabRequest**
  - Fields: request_id, priority, status, clinical_notes
  - Timing: requested_at, sample_collected_at, completed_at
  - Priority: routine, urgent, emergency
  - Status: pending, sample_collected, in_progress, completed, cancelled
  - Relationships: Many-to-One with Patient, Many-to-One with Doctor, Many-to-One with Appointment, One-to-Many with LabRequestItem

- **LabRequestItem**
  - Fields: notes
  - Relationships: Many-to-One with LabRequest, Many-to-One with LabTest, One-to-One with LabResult

- **LabResult**
  - Fields: result_value, is_abnormal, notes
  - Verification: performed_by, verified_by, verified_at
  - Relationships: One-to-One with LabRequestItem, Many-to-One with User (performed_by), Many-to-One with User (verified_by)

### Billing Module

#### Models:
- **Invoice**
  - Fields: invoice_number, invoice_date, due_date, status
  - Financial: subtotal, tax_amount, discount_amount, total_amount, amount_paid
  - Status: draft, sent, partial, paid, overdue, cancelled
  - Property: balance_due
  - Relationships: Many-to-One with Patient, Many-to-One with Appointment, One-to-Many with InvoiceItem, One-to-Many with Payment, One-to-Many with InsuranceClaim, One-to-Many with Receipt, One-to-Many with Transaction

- **InvoiceItem**
  - Fields: description, quantity, unit_price, total
  - Reference: item_type, reference_id
  - Relationship: Many-to-One with Invoice

- **Payment**
  - Fields: payment_id, amount, payment_method, status
  - Details: transaction_id, notes
  - Methods: cash, card, bank_transfer, insurance, online
  - Status: pending, completed, failed, refunded
  - Relationships: Many-to-One with Invoice, Many-to-One with User (received_by), One-to-Many with Receipt, One-to-Many with Transaction

- **InsuranceClaim**
  - Fields: claim_number, insurance_provider, insurance_number
  - Financial: claim_amount, approved_amount
  - Status: draft, submitted, processing, approved, rejected, partially_approved
  - Timing: submitted_date, approved_date
  - Relationships: Many-to-One with Invoice, Many-to-One with Patient

- **Expense**
  - Fields: expense_number, expense_type, description, amount
  - Details: category, vendor, invoice_reference
  - Status: pending, approved, paid, rejected
  - Types: salary, utilities, supplies, equipment, maintenance, rent, insurance, marketing
  - Relationships: Many-to-One with User (approved_by), One-to-Many with Transaction

- **Receipt**
  - Fields: receipt_number, receipt_date, amount, payment_method
  - Details: received_from, notes
  - Relationships: Many-to-One with Payment, Many-to-One with Invoice, Many-to-One with User (generated_by)

- **Transaction**
  - Fields: transaction_number, transaction_type, amount, status
  - Details: reference_number, description
  - Types: invoice_payment, expense_payment, refund, adjustment, deposit, withdrawal
  - Relationships: Many-to-One with Invoice, Many-to-One with Payment, Many-to-One with Expense, Many-to-One with User (processed_by)

### AI Services Module

#### Models:
- **AIServiceLog**
  - Fields: service_type, request_data, response_data, status
  - Performance: processing_time_ms, model_used
  - Services: diagnosis, treatment, risk_assessment, drug_interaction, symptom_analysis, appointment_optimization
  - Status: pending, processing, completed, failed
  - Relationships: Many-to-One with Patient, Many-to-One with User

- **MedicalKnowledgeBase**
  - Fields: category, title, content, keywords
  - AI: confidence_score, source
  - Categories: symptoms, diseases, treatments, medications, guidelines

- **AIModelTraining**
  - Fields: model_name, model_version, training_data_size
  - Metrics: accuracy, precision, recall, f1_score
  - Performance: training_time_minutes, model_path, parameters
  - Relationships: Many-to-One with User (trained_by)

- **AIMedicalReport**
  - Fields: report_type, file_type, file, file_name, file_size
  - Processing: status, extracted_text, error_message
  - Types: lab_report, prescription, radiology, pathology, discharge_summary
  - File Types: pdf, image
  - Status: uploaded, processing, completed, failed
  - Relationships: Many-to-One with Patient, Many-to-One with User (uploaded_by), One-to-One with AIReportAnalysis

- **AIReportAnalysis**
  - Fields: summary, patient_friendly_explanation, recommendations
  - Analysis: abnormal_values, normal_values, follow_up_actions
  - AI: confidence_score, processing_time_ms, ai_model_used
  - Relationship: One-to-One with AIMedicalReport

- **ChatSession**
  - Fields: session_id, ip_address, user_agent, status
  - Activity: started_at, ended_at, message_count, last_activity
  - Status: active, closed, archived
  - Relationships: Many-to-One with User, Many-to-One with Patient, One-to-Many with ChatMessage

- **ChatMessage**
  - Fields: role, content, category
  - AI: tokens_used, processing_time_ms
  - Moderation: is_flagged, moderation_reason
  - Roles: user, assistant, system
  - Categories: faq, appointment, medicine, hospital_info, patient_assistance, general
  - Relationship: Many-to-One with ChatSession, One-to-Many with ChatbotFeedback

- **ChatbotKnowledge**
  - Fields: category, question, answer, keywords
  - Priority: priority, usage_count
  - Categories: faq, appointment, medicine, hospital_info, services, policies, emergency
  - Relationships: Many-to-One with User (created_by)

- **ChatbotFeedback**
  - Fields: rating, is_helpful, comment
  - Rating: 1-5 scale
  - Relationship: Many-to-One with ChatMessage

### Notifications Module

#### Models:
- **Notification**
  - Fields: notification_type, title, message, data
  - Priority: priority, action_url
  - Status: unread, read, archived
  - Types: appointment, prescription, lab_result, payment, system, alert
  - Relationship: Many-to-One with User

- **NotificationTemplate**
  - Fields: name, code, subject, body, channel
  - Variables: JSON field for template variables
  - Channels: email, sms, push, in_app
  - Relationship: One-to-Many with NotificationLog

- **NotificationLog**
  - Fields: channel, recipient_address, subject, content
  - Status: pending, sent, failed, delivered
  - Relationships: Many-to-One with User, Many-to-One with NotificationTemplate

- **NotificationPreference**
  - Fields: email_notifications, sms_notifications, push_notifications
  - Types: in_app_notifications, appointment_reminders, prescription_alerts
  - Additional: lab_result_alerts, payment_alerts, marketing_emails
  - Relationship: One-to-One with User

### Analytics Module

#### Models:
- **Report**
  - Fields: name, report_type, category, description
  - Data: data (JSON), file_path
  - Types: daily, weekly, monthly, quarterly, yearly, custom
  - Categories: appointments, patients, revenue, inventory, staff, laboratory, pharmacy
  - Relationships: Many-to-One with User (generated_by)

- **DashboardWidget**
  - Fields: name, widget_type, title, description
  - Configuration: config (JSON), position
  - Types: chart, counter, table, list

- **Metric**
  - Fields: name, code, description, value, unit
  - Category: category
  - Relationship: Many-to-One with recorded_at

### Dashboard Module

#### Models:
- **DashboardLayout**
  - Fields: widgets (JSON), theme, sidebar_collapsed
  - Themes: light, dark
  - Relationship: One-to-One with User

- **Notification** (Dashboard-specific)
  - Fields: title, message, notification_type, action_url
  - Types: info, success, warning, error
  - Relationship: Many-to-One with User

- **ActivityLog**
  - Fields: action, description, ip_address, user_agent
  - Relationship: Many-to-One with User

- **SystemHealth**
  - Fields: metric_name, metric_value (JSON), status
  - Status: healthy, warning, critical

### Website Module

#### Models:
- **Page**
  - Fields: title, slug, content, meta_title, meta_description
  - CMS: is_published

- **ContactMessage**
  - Fields: name, email, subject, message
  - Status: is_read

- **Department** (Website)
  - Fields: name, slug, description, icon, image
  - Display: is_active, order

- **Doctor** (Website)
  - Fields: name, slug, specialization, qualification
  - Details: experience_years, gender, image, about
  - Schedule: available_days, available_time
  - Performance: rating, total_reviews
  - Display: is_featured, is_active
  - Social: linkedin_url, twitter_url
  - Relationships: Many-to-One with Department, One-to-One with User

- **Service**
  - Fields: name, slug, description, icon, image
  - Pricing: price
  - Display: is_featured, is_active, order
  - Relationships: Many-to-One with Department

- **BlogPost**
  - Fields: title, slug, excerpt, content, featured_image
  - Publishing: status, is_featured, published_at
  - SEO: meta_title, meta_description
  - Analytics: views
  - Relationships: Many-to-One with User (author)

- **Testimonial**
  - Fields: patient_name, patient_image, role, content
  - Rating: rating (1-5)
  - Display: is_featured, is_active

- **FAQ**
  - Fields: question, answer, category
  - Display: order, is_active

- **SiteSettings**
  - Fields: site_name, site_tagline, logo, favicon
  - Contact: address, phone, email, emergency_phone
  - Social: facebook_url, twitter_url, instagram_url, linkedin_url, youtube_url
  - SEO: meta_keywords, meta_description
  - Operations: working_hours, google_maps_embed

---

## Functionality by Module

### Authentication Module

**Features Implemented:**
1. **User Management**
   - Custom User model with email-based authentication
   - Role-based access control (Admin, Doctor, Receptionist, Pharmacist, Lab Staff, Patient)
   - Profile management with extended fields
   - Email and phone verification

2. **Security Features**
   - Account lockout after 5 failed login attempts (30 minutes)
   - Password policy enforcement (8+ chars, uppercase, lowercase, digit, special char)
   - Two-factor authentication (TOTP) with QR code generation
   - Session tracking with expiration
   - Device tracking and trusted devices
   - IP address logging on login
   - Comprehensive audit logging

3. **Authentication Methods**
   - JWT token authentication with refresh tokens
   - Session-based authentication for web
   - Token rotation and blacklisting
   - Password reset with email verification
   - Email verification for new accounts

4. **Permissions & RBAC**
   - Django Groups synced with roles
   - Custom permission classes for DRF
   - Queryset filtering by role
   - Middleware-based route protection
   - Fine-grained module permissions

5. **Audit Trail**
   - Login/logout logging
   - Password change tracking
   - Profile update logging
   - Role change tracking
   - Failed login attempts
   - Device addition/removal

### Patients Module

**Features Implemented:**
1. **Patient Registration**
   - Complete patient profile with demographics
   - Unique patient ID generation
   - Emergency contact management
   - Insurance information
   - Blood group tracking

2. **Medical Records**
   - Comprehensive medical history
   - Visit records with diagnosis and treatment
   - Chief complaint and symptoms tracking
   - Follow-up scheduling
   - Doctor notes and prescriptions

3. **Vital Signs**
   - Temperature, blood pressure, heart rate
   - Respiratory rate, oxygen saturation
   - Weight and height tracking
   - Historical vital signs chart
   - Recorded by staff tracking

4. **Allergy Management**
   - Allergen tracking with severity levels
   - Reaction documentation
   - Active/inactive allergy status
   - Diagnosed date tracking

5. **Medical Reports**
   - Upload lab results, radiology reports
   - File type validation (PDF, images, documents)
   - Confidential report flagging
   - Report date tracking
   - File size limits (10MB)

6. **Prescriptions**
   - Medication prescriptions with dosage
   - Frequency and duration tracking
   - Refill management
   - Active/inactive status
   - Start and end dates

7. **Patient Timeline**
   - Comprehensive activity timeline
   - Event categorization
   - Related record linking
   - Performed by tracking
   - Metadata storage

8. **Patient Portal**
   - Personal dashboard
   - Appointment viewing
   - Medical history access (read-only)
   - Lab results viewing
   - Prescription viewing
   - Profile editing

### Doctors Module

**Features Implemented:**
1. **Doctor Profiles**
   - Professional information
   - License number tracking
   - Qualification and experience
   - Consultation fee management
   - Bio and availability

2. **Department Management**
   - Hospital departments
   - Department codes
   - Floor location
   - Active/inactive status

3. **Specializations**
   - Doctor specializations
   - Many-to-many relationship
   - Specialization codes
   - Description and active status

4. **Schedule Management**
   - Weekly schedule configuration
   - Day-wise availability
   - Time slot management
   - Available/unavailable status

5. **Availability Exceptions**
   - Specific date availability
   - Emergency-only slots
   - Reason tracking
   - Override weekly schedule

6. **Patient Notes**
   - Private doctor notes
   - Note categorization
   - Alert flagging
   - Doctor-patient linking

7. **Doctor Reports**
   - Report upload for patients
   - Report type categorization
   - Confidential flagging
   - File management

8. **Performance Statistics**
   - Total patients count
   - Appointment statistics
   - Rating tracking
   - Prescription and report counts
   - Auto-updated metrics

9. **Doctor Dashboard**
   - Appointment management
   - Patient list
   - Schedule view
   - Performance metrics
   - AI assistant integration

### Appointments Module

**Features Implemented:**
1. **Appointment Booking**
   - Patient-doctor appointment scheduling
   - Appointment type selection
   - Reason and symptoms tracking
   - Status management
   - Payment tracking

2. **Appointment Types**
   - Consultation
   - Follow-up
   - Emergency
   - Surgery
   - Lab test
   - Checkup

3. **Status Management**
   - Scheduled, confirmed, in_progress
   - Completed, cancelled, no_show
   - Cancellation reason tracking
   - Timestamp tracking

4. **Time Slot Management**
   - Doctor availability slots
   - Duration configuration (5-240 minutes)
   - Slot status (available, booked, blocked)
   - Emergency slot flagging
   - Priority levels (0-10)

5. **Queue Management**
   - Queue number assignment
   - Priority levels (low, normal, high, emergency)
   - Wait time tracking
   - Consultation duration tracking
   - Queue status management

6. **Appointment Feedback**
   - Patient rating (1-5 stars)
   - Comments collection
   - Recommendation tracking
   - One-to-one with appointment

7. **Appointment Reminders**
   - Multiple reminder types (email, SMS, push, WhatsApp)
   - Scheduled reminders
   - Status tracking (pending, sent, delivered, failed)
   - Retry mechanism
   - Error logging

8. **AI-Powered Scheduling**
   - Intelligent slot recommendations
   - Real availability checking
   - Urgency-based prioritization
   - Symptom-based doctor matching
   - OpenAI integration

### Pharmacy Module

**Features Implemented:**
1. **Medication Inventory**
   - Complete medication catalog
   - Generic name tracking
   - Category management
   - Manufacturer and supplier linking
   - Barcode support

2. **Stock Management**
   - Stock quantity tracking
   - Minimum stock threshold
   - Reorder quantity configuration
   - Low stock alerts
   - Expiry date tracking
   - Near expiry warnings (30 days)

3. **Pricing Management**
   - Unit price and selling price
   - Profit margin calculation
   - Stock value calculation
   - Potential revenue tracking
   - Discount support

4. **Prescription Management**
   - Prescription creation
   - Prescription items with medications
   - Dosage and frequency tracking
   - Dispensing status
   - Payment tracking

5. **Inventory Transactions**
   - Purchase, sale, return tracking
   - Stock adjustments
   - Expiry and damage logging
   - Transfer tracking
   - Cost calculation
   - Reference linking

6. **Purchase Orders**
   - Supplier management
   - Order workflow (draft → approved → ordered → received)
   - Approval workflow
   - Financial tracking (subtotal, tax, discount)
   - Delivery date tracking

7. **Purchase Order Items**
   - Medication quantity tracking
   - Received quantity tracking
   - Cost calculation
   - Batch number and expiry date
   - Partial receiving support

8. **Stock Alerts**
   - Low stock alerts
   - Out of stock alerts
   - Near expiry alerts
   - Expired medication alerts
   - Severity levels (info, warning, critical)
   - Resolution tracking

9. **Pharmacy Dashboard**
   - Inventory overview
   - Low stock items
   - Expiring medications
   - Pending prescriptions
   - Purchase order management

### Laboratory Module

**Features Implemented:**
1. **Lab Test Catalog**
   - Test name and code
   - Category management
   - Sample type specification
   - Normal range documentation
   - Price management
   - Preparation instructions

2. **Lab Request Management**
   - Test request creation
   - Patient and doctor linking
   - Appointment linking
   - Priority levels (routine, urgent, emergency)
   - Status tracking (pending → sample_collected → in_progress → completed)

3. **Lab Request Items**
   - Multiple tests per request
   - Individual test notes
   - Lab test catalog linking

4. **Lab Results**
   - Result value entry
   - Abnormal value flagging
   - Notes and comments
   - Performed by tracking
   - Verification workflow
   - Verified by and verified at

5. **Laboratory Dashboard**
   - Pending requests
   - Sample collection queue
   - Results entry
   - Verification queue
   - Test catalog management

### Billing Module

**Features Implemented:**
1. **Invoice Management**
   - Invoice creation with unique numbers
   - Patient and appointment linking
   - Multiple invoice items
   - Financial calculations (subtotal, tax, discount, total)
   - Status tracking (draft, sent, partial, paid, overdue, cancelled)
   - Balance due calculation

2. **Invoice Items**
   - Description and quantity
   - Unit price and total
   - Item type categorization
   - Reference ID linking

3. **Payment Processing**
   - Multiple payment methods (cash, card, bank_transfer, insurance, online)
   - Payment status tracking
   - Transaction ID support
   - Received by tracking
   - Payment date logging

4. **Insurance Claims**
   - Claim number generation
   - Insurance provider and number
   - Claim amount and approved amount
   - Status workflow (draft → submitted → processing → approved/rejected)
   - Submission and approval dates
   - Rejection reason tracking

5. **Expense Management**
   - Expense categorization (salary, utilities, supplies, equipment, etc.)
   - Vendor tracking
   - Invoice reference
   - Approval workflow
   - Approved by and date tracking

6. **Receipt Generation**
   - Receipt number generation
   - Payment and invoice linking
   - Amount and payment method
   - Received from tracking
   - Generated by tracking

7. **Transaction Logging**
   - Comprehensive transaction tracking
   - Transaction types (payment, expense, refund, adjustment, deposit, withdrawal)
   - Reference linking
   - Status tracking
   - Processed by tracking

8. **Billing Dashboard**
   - Invoice management
   - Payment tracking
   - Insurance claims
   - Expense reports
   - Financial summaries

### AI Services Module

**Features Implemented:**
1. **Symptom Checker**
   - AI-powered symptom analysis
   - Patient context integration
   - Diagnosis assistance
   - Treatment recommendations
   - OpenAI GPT-4 integration
   - Request/response logging

2. **Treatment Recommendations**
   - AI-based treatment suggestions
   - Patient medical history consideration
   - Drug interaction checking
   - Dosage recommendations
   - Alternative treatments

3. **Risk Assessment**
   - Patient risk prediction
   - Chronic condition analysis
   - Vital signs evaluation
   - Lab result interpretation
   - Risk score calculation

4. **Medical Report Analysis**
   - OCR text extraction from PDFs and images
   - Tesseract OCR integration
   - PDF to image conversion
   - AI-powered report summarization
   - Abnormal value detection
   - Patient-friendly explanations
   - Follow-up recommendations
   - Confidence scoring
   - Processing time tracking

5. **AI Chatbot**
   - Healthcare chatbot
   - Session management
   - Message history
   - Category-based responses
   - Knowledge base integration
   - Feedback collection
   - Moderation flagging
   - Token usage tracking

6. **Medical Knowledge Base**
   - Symptoms, diseases, treatments
   - Medications and guidelines
   - Confidence scoring
   - Source attribution
   - Active/inactive status

7. **AI Model Training**
   - Model versioning
   - Training data tracking
   - Performance metrics (accuracy, precision, recall, F1)
   - Training time logging
   - Parameter storage

8. **Appointment Optimization**
   - AI-powered slot recommendations
   - Real availability analysis
   - Urgency-based scheduling
   - Doctor-patient matching

9. **AI Service Logging**
   - All AI calls logged
   - Request/response data
   - Processing time tracking
   - Model used tracking
   - Error logging
   - Patient and user linking

### Notifications Module

**Features Implemented:**
1. **In-App Notifications**
   - Real-time notifications
   - Type categorization (appointment, prescription, lab_result, payment, system, alert)
   - Priority levels (low, medium, high)
   - Status tracking (unread, read, archived)
   - Action URL support
   - Read timestamp

2. **Notification Templates**
   - Template management
   - Variable substitution
   - Multiple channels (email, SMS, push, in-app)
   - Subject and body templates
   - Active/inactive status

3. **Notification Logging**
   - All sent notifications logged
   - Recipient tracking
   - Channel tracking
   - Status tracking (pending, sent, failed, delivered)
   - Error message logging
   - Sent timestamp

4. **Notification Preferences**
   - User preference management
   - Channel preferences (email, SMS, push, in-app)
   - Type preferences (appointment reminders, prescription alerts, lab result alerts, payment alerts)
   - Marketing email opt-out

5. **Celery Integration**
   - Background notification sending
   - Scheduled notifications
   - Retry mechanism
   - Error handling

6. **Smart Notification Engine**
   - Appointment reminders (24h, 2h before)
   - Abnormal lab result alerts
   - Prescription refill reminders
   - Payment due notifications
   - System alerts

### Analytics Module

**Features Implemented:**
1. **Report Generation**
   - Multiple report types (daily, weekly, monthly, quarterly, yearly, custom)
   - Category-based reports (appointments, patients, revenue, inventory, staff, laboratory, pharmacy)
   - JSON data storage
   - File export support
   - Generated by tracking

2. **Dashboard Widgets**
   - Widget types (chart, counter, table, list)
   - Configuration via JSON
   - Position management
   - Active/inactive status

3. **Custom Metrics**
   - Metric tracking
   - Value and unit storage
   - Category organization
   - Timestamp tracking

4. **Analytics Dashboard**
   - Revenue reports
   - Appointment trends
   - Patient statistics
   - Staff performance
   - Inventory analysis

### Dashboard Module

**Features Implemented:**
1. **Dashboard Layouts**
   - User-specific layouts
   - Widget configuration (JSON)
   - Theme selection (light/dark)
   - Sidebar collapse state

2. **Dashboard Notifications**
   - Type-based notifications (info, success, warning, error)
   - Action URL support
   - Read/unread status
   - User-specific

3. **Activity Logging**
   - User action tracking
   - IP address logging
   - User agent tracking
   - Description and details

4. **System Health Monitoring**
   - Metric name and value
   - Status tracking (healthy, warning, critical)
   - Timestamp logging

5. **Role-Based Dashboards**
   - Admin dashboard (full system access)
   - Doctor dashboard (appointments, patients, AI)
   - Patient dashboard (personal health)
   - Receptionist dashboard (registration, appointments)
   - Pharmacist dashboard (inventory, prescriptions)
   - Lab Staff dashboard (tests, results)

### Website Module

**Features Implemented:**
1. **CMS Pages**
   - Dynamic page creation
   - Slug-based URLs
   - Content management
   - SEO meta tags
   - Publish/unpublish status

2. **Contact Form**
   - Contact message collection
   - Name, email, subject, message
   - Read/unread status

3. **Department Pages**
   - Hospital department listing
   - Department descriptions
   - Icon and image support
   - Active/inactive status
   - Ordering

4. **Doctor Profiles (Public)**
   - Public doctor directory
   - Specialization display
   - Qualification and experience
   - Consultation fees
   - Availability information
   - Rating and reviews
   - Featured doctor support
   - Social media links

5. **Service Pages**
   - Hospital services listing
   - Service descriptions
   - Pricing information
   - Department linking
   - Featured services

6. **Blog**
   - Blog post management
   - Rich content support
   - Featured images
   - Author tracking
   - Category organization
   - SEO optimization
   - View counting
   - Publishing workflow

7. **Testimonials**
   - Patient testimonials
   - Rating support
   - Patient images
   - Featured testimonials
   - Active/inactive status

8. **FAQ Section**
   - FAQ management
   - Question and answer
   - Category organization
   - Ordering
   - Active/inactive status

9. **Site Settings**
   - Global site configuration
   - Logo and favicon
   - Contact information
   - Social media links
   - SEO settings
   - Working hours
   - Google Maps integration

---

## API Endpoints

### Authentication API
- `POST /api/auth/api/login/` - User login (JWT)
- `POST /api/auth/api/register/` - Register patient account
- `POST /api/auth/api/token/refresh/` - Refresh JWT token
- `POST /api/auth/api/logout/` - User logout
- `POST /api/auth/api/password/reset/` - Request password reset
- `POST /api/auth/api/password/reset/confirm/` - Confirm password reset
- `POST /api/auth/api/email/verify/` - Verify email address
- `POST /api/auth/api/2fa/setup/` - Setup 2FA
- `POST /api/auth/api/2fa/verify/` - Verify 2FA code
- `GET /api/auth/api/user/` - Get current user
- `PUT /api/auth/api/user/` - Update current user

### Patients API
- `GET /api/patients/` - List patients
- `POST /api/patients/` - Create patient
- `GET /api/patients/{id}/` - Retrieve patient
- `PUT /api/patients/{id}/` - Update patient
- `DELETE /api/patients/{id}/` - Delete patient
- `GET /api/patients/{id}/medical-records/` - List medical records
- `POST /api/patients/{id}/medical-records/` - Create medical record
- `GET /api/patients/{id}/vital-signs/` - List vital signs
- `POST /api/patients/{id}/vital-signs/` - Create vital signs
- `GET /api/patients/{id}/allergies/` - List allergies
- `POST /api/patients/{id}/allergies/` - Create allergy
- `GET /api/patients/{id}/prescriptions/` - List prescriptions
- `GET /api/patients/{id}/timeline/` - Get patient timeline

### Doctors API
- `GET /api/doctors/` - List doctors
- `POST /api/doctors/` - Create doctor
- `GET /api/doctors/{id}/` - Retrieve doctor
- `PUT /api/doctors/{id}/` - Update doctor
- `GET /api/doctors/{id}/schedule/` - Get doctor schedule
- `PUT /api/doctors/{id}/schedule/` - Update doctor schedule
- `GET /api/doctors/{id}/availability/` - Get doctor availability
- `GET /api/departments/` - List departments
- `GET /api/specializations/` - List specializations

### Appointments API
- `GET /api/appointments/appointments/` - List appointments
- `POST /api/appointments/appointments/` - Create appointment
- `GET /api/appointments/appointments/{id}/` - Retrieve appointment
- `PUT /api/appointments/appointments/{id}/` - Update appointment
- `DELETE /api/appointments/appointments/{id}/` - Cancel appointment
- `POST /api/appointments/ai-schedule/` - AI-powered slot recommendations
- `GET /api/appointments/time-slots/` - List available time slots
- `GET /api/appointments/queue/` - Get queue status
- `POST /api/appointments/queue/{id}/call/` - Call next patient
- `POST /api/appointments/queue/{id}/complete/` - Complete consultation

### Pharmacy API
- `GET /api/pharmacy/medications/` - List medications
- `POST /api/pharmacy/medications/` - Create medication
- `GET /api/pharmacy/medications/{id}/` - Retrieve medication
- `PUT /api/pharmacy/medications/{id}/` - Update medication
- `GET /api/pharmacy/prescriptions/` - List prescriptions
- `POST /api/pharmacy/prescriptions/` - Create prescription
- `PUT /api/pharmacy/prescriptions/{id}/dispense/` - Dispense prescription
- `GET /api/pharmacy/purchase-orders/` - List purchase orders
- `POST /api/pharmacy/purchase-orders/` - Create purchase order
- `GET /api/pharmacy/stock-alerts/` - List stock alerts
- `GET /api/pharmacy/suppliers/` - List suppliers

### Laboratory API
- `GET /api/laboratory/lab-tests/` - List lab tests
- `POST /api/laboratory/lab-tests/` - Create lab test
- `GET /api/laboratory/lab-requests/` - List lab requests
- `POST /api/laboratory/lab-requests/` - Create lab request
- `GET /api/laboratory/lab-requests/{id}/` - Retrieve lab request
- `PUT /api/laboratory/lab-requests/{id}/` - Update lab request
- `POST /api/laboratory/lab-requests/{id}/collect-sample/` - Mark sample collected
- `POST /api/laboratory/lab-results/` - Submit lab result
- `PUT /api/laboratory/lab-results/{id}/verify/` - Verify lab result

### Billing API
- `GET /api/billing/invoices/` - List invoices
- `POST /api/billing/invoices/` - Create invoice
- `GET /api/billing/invoices/{id}/` - Retrieve invoice
- `PUT /api/billing/invoices/{id}/` - Update invoice
- `POST /api/billing/payments/` - Create payment
- `GET /api/billing/payments/` - List payments
- `GET /api/billing/insurance-claims/` - List insurance claims
- `POST /api/billing/insurance-claims/` - Create insurance claim
- `GET /api/billing/expenses/` - List expenses
- `POST /api/billing/expenses/` - Create expense
- `GET /api/billing/receipts/` - List receipts

### AI Services API
- `POST /api/ai-services/api/symptom-checker/` - AI diagnosis assistance
- `POST /api/ai-services/api/treatment/` - Treatment recommendations
- `POST /api/ai-services/api/risk-assessment/` - Risk prediction
- `POST /api/ai-services/api/reports/upload/` - Medical report upload & analysis
- `GET /api/ai-services/api/reports/` - List uploaded reports
- `GET /api/ai-services/api/reports/{id}/analysis/` - Get report analysis
- `POST /api/ai-services/api/reports/{id}/reanalyze/` - Re-process report
- `POST /api/ai-services/api/chatbot/message/` - Healthcare chatbot
- `GET /api/ai-services/api/chatbot/sessions/` - List chat sessions
- `GET /api/ai-services/api/logs/` - List AI service logs

### Notifications API
- `GET /api/notifications/` - List notifications
- `PUT /api/notifications/{id}/read/` - Mark notification as read
- `GET /api/notifications/preferences/` - Get notification preferences
- `PUT /api/notifications/preferences/` - Update notification preferences
- `GET /api/notifications/templates/` - List notification templates

### Analytics API
- `GET /api/analytics/reports/` - List reports
- `POST /api/analytics/reports/` - Generate report
- `GET /api/analytics/widgets/` - List dashboard widgets
- `GET /api/analytics/metrics/` - List metrics

---

## Frontend Pages

### Authentication Pages
- `/login/` - Login page
- `/register/` - Patient registration
- `/logout/` - Logout
- `/password/reset/` - Password reset request
- `/password/reset/confirm/` - Password reset confirmation
- `/email/verify/` - Email verification
- `/two-factor/setup/` - 2FA setup
- `/two-factor/verify/` - 2FA verification

### Dashboard Pages
- `/admin-dashboard/` - Admin dashboard
- `/doctor/dashboard/` - Doctor dashboard
- `/patient/dashboard/` - Patient dashboard
- `/admin-dashboard/receptionist/` - Receptionist dashboard
- `/pharmacy/dashboard/` - Pharmacist dashboard
- `/laboratory/` - Laboratory dashboard

### Patient Portal Pages
- `/patient/dashboard/` - Patient overview
- `/patient/appointments/` - Patient appointments
- `/patient/reports/` - Medical history (read-only)
- `/patient/lab-results/` - Lab results (read-only)
- `/patient/prescriptions/` - Prescriptions (read-only)
- `/patient/billing/` - Invoices and payments
- `/patient/profile/` - Profile editing

### Appointment Pages
- `/appointments/book/` - Book appointment
- `/appointments/queue/` - Queue management
- `/appointments/schedule/` - View schedule

### AI Services Pages
- `/ai-services/symptom-checker/` - AI symptom checker
- `/ai-services/medical-reports/` - Medical report analyzer
- `/ai-services/chatbot/` - Healthcare chatbot

### Pharmacy Pages
- `/pharmacy/inventory/` - Medication inventory
- `/pharmacy/prescriptions/` - Prescription management
- `/pharmacy/purchase-orders/` - Purchase orders

### Laboratory Pages
- `/laboratory/tests/` - Lab test catalog
- `/laboratory/requests/` - Lab requests
- `/laboratory/results/` - Lab results

### Billing Pages
- `/billing/invoices/` - Invoice management
- `/billing/payments/` - Payment processing
- `/billing/expenses/` - Expense tracking

### Website Pages
- `/` - Home page
- `/about/` - About page
- `/departments/` - Departments listing
- `/doctors/` - Doctor directory
- `/services/` - Services listing
- `/blog/` - Blog listing
- `/contact/` - Contact page
- `/faq/` - FAQ page

---

## Security Features

### Authentication Security
1. **Password Security**
   - Minimum 8 characters
   - Uppercase and lowercase required
   - Digit required
   - Special character required
   - Password hashing with bcrypt
   - Password change tracking

2. **Account Lockout**
   - 5 failed login attempts
   - 30-minute lockout duration
   - Automatic unlock after timeout
   - Lock notification

3. **Two-Factor Authentication**
   - TOTP-based 2FA
   - QR code generation
   - Backup codes support
   - Per-device 2FA

4. **Session Management**
   - Session expiration
   - Session tracking
   - IP address logging
   - User agent logging
   - Multiple session support

5. **Device Tracking**
   - Device fingerprinting
   - Trusted device marking
   - New device alerts
   - Device management

### Authorization Security
1. **Role-Based Access Control**
   - 6 user roles (Admin, Doctor, Receptionist, Pharmacist, Lab Staff, Patient)
   - Django Groups integration
   - Permission synchronization
   - Custom permission classes

2. **API Security**
   - JWT token authentication
   - Token refresh mechanism
   - Token blacklisting
   - Permission checks on all endpoints
   - Queryset filtering by role

3. **Middleware Protection**
   - Role-based route protection
   - Session validation
   - IP-based restrictions
   - Request logging

### Data Security
1. **Audit Logging**
   - All user actions logged
   - Login/logout tracking
   - Data access logging
   - Failed attempt logging
   - IP address tracking

2. **Data Encryption**
   - Passwords hashed
   - Sensitive data encryption
   - TLS/SSL in production
   - Secure file storage

3. **Input Validation**
   - SQL injection prevention
   - XSS protection
   - CSRF protection
   - File upload validation
   - Email validation
   - Phone number validation

### Rate Limiting
- API rate limiting
- Login attempt limiting
- Request throttling
- DDoS protection

---

## AI Services Integration

### OpenAI Integration
- **Model**: GPT-4 (configurable)
- **API Key**: Required in environment variables
- **Services**:
  - Symptom checker
  - Treatment recommendations
  - Risk assessment
  - Report analysis
  - Chatbot responses

### OCR Integration
- **Engine**: Tesseract OCR
- **Supported Formats**: PDF, JPG, JPEG, PNG
- **Features**:
  - Text extraction from PDFs
  - Text extraction from images
  - PDF to image conversion
  - Multi-page PDF support
  - Fallback strategies

### AI Report Analysis
- **Report Types**: Lab reports, prescriptions, radiology, pathology, discharge summaries
- **Features**:
  - Text extraction via OCR
  - AI-powered summarization
  - Abnormal value detection
  - Patient-friendly explanations
  - Follow-up recommendations
  - Confidence scoring
  - Processing time tracking

### AI Chatbot
- **Features**:
  - Healthcare Q&A
  - Appointment assistance
  - Medication information
  - Hospital information
  - Session management
  - Message history
  - Feedback collection
  - Moderation

### AI Service Logging
- All AI calls logged
- Request/response data stored
- Processing time tracked
- Model used recorded
- Error logging
- Patient context integration

---

## Background Tasks

### Celery Integration
- **Broker**: Redis
- **Tasks**:
  - Email sending
  - SMS sending
  - Notification processing
  - OCR processing
  - AI report analysis
  - Report generation
  - Data cleanup

### Scheduled Tasks (Celery Beat)
- **Hourly**: Full notification run
- **8 AM / 8 PM**: Appointment reminders
- **9:30 AM**: Prescription refill reminders
- **Daily**: Stock expiry checks
- **Weekly**: Report generation
- **Monthly**: Data archiving

### Notification Engine
- **Appointment Reminders**: 24 hours and 2 hours before
- **Lab Result Alerts**: When results are ready
- **Prescription Alerts**: When refills are due
- **Payment Alerts**: When payments are due
- **System Alerts**: Critical system events

### Manual Task Execution
```bash
python manage.py run_notifications
```

---

## Summary

This Hospital Management System is a comprehensive, production-ready healthcare platform with:

- **13 Django applications** covering all hospital operations
- **50+ data models** with complex relationships
- **100+ API endpoints** for full system access
- **40+ frontend pages** for different user roles
- **Enterprise-grade security** with 2FA, audit logging, and RBAC
- **AI integration** with OpenAI for intelligent medical services
- **OCR capabilities** for medical report analysis
- **Background task processing** with Celery
- **Comprehensive notification system** with multiple channels
- **Analytics and reporting** for data-driven decisions
- **Role-based dashboards** for all user types
- **Public website** with CMS capabilities

The system is modular, scalable, and follows Django best practices with proper separation of concerns, comprehensive error handling, and extensive logging throughout.
