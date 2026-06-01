# Database Design - Hospital Management System

## Overview

This document describes the database schema design for the Hospital Management System, including all tables, relationships, and design decisions.

## Database Schema

### Entity Relationship Diagram (ERD)

```
┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│     User     │───────│   Patient    │───────│ MedicalRecord│
│ (Auth)       │ 1   N │              │ 1   N │              │
└──────────────┘       └──────────────┘       └──────────────┘
       │                      │
       │ 1                 1 N│
       │                      │
       ▼                      ▼
┌──────────────┐       ┌──────────────┐
│ UserProfile  │       │ VitalSigns   │
│              │       │              │
└──────────────┘       └──────────────┘

┌──────────────┐       ┌──────────────┐       ┌──────────────┐
│   Doctor     │───────│ Appointment  │───────│ Appointment  │
│              │ 1   N │              │ 1   1 │   Feedback   │
└──────────────┘       └──────────────┘       └──────────────┘
       │                      │
       │ N                 N 1│
       │                      │
       ▼                      ▼
┌──────────────┐       ┌──────────────┐
│ Department   │       │   Patient    │
│              │       │              │
└──────────────┘       └──────────────┘

┌──────────────┐       ┌──────────────┐
│ Medication   │───────│ Prescription │───────│ Prescription  │
│              │ 1   N │              │ 1   N │     Item      │
└──────────────┘       └──────────────┘       └──────────────┘

┌──────────────┐       ┌──────────────┐
│   LabTest    │───────│  LabRequest  │───────│ LabRequest   │
│              │ 1   N │              │ 1   N │     Item      │
└──────────────┘       └──────────────┘       └──────────────┘
                                              │
                                              │ 1   1
                                              ▼
                                     ┌──────────────┐
                                     │  LabResult   │
                                     │              │
                                     └──────────────┘

┌──────────────┐       ┌──────────────┐
│   Invoice    │───────│ Invoice Item │
│              │ 1   N │              │
└──────────────┘       └──────────────┘
       │
       │ 1   N
       ▼
┌──────────────┐
│   Payment    │
│              │
└──────────────┘

┌──────────────┐       ┌──────────────┐
│ Notification │───────│ Notification │
│              │ 1   N │  Template    │
└──────────────┘       └──────────────┘
```

## Table Definitions

### Authentication Module

#### users
Custom user model extending Django's AbstractUser.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| username | VARCHAR(150) | UNIQUE | Username |
| email | VARCHAR(254) | UNIQUE, NOT NULL | Email address |
| first_name | VARCHAR(150) | | First name |
| last_name | VARCHAR(150) | | Last name |
| phone_number | VARCHAR(20) | | Phone number |
| role | VARCHAR(20) | NOT NULL | User role (admin, doctor, nurse, etc.) |
| date_of_birth | DATE | | Date of birth |
| profile_picture | VARCHAR(100) | | Profile picture path |
| is_email_verified | BOOLEAN | DEFAULT FALSE | Email verification status |
| is_phone_verified | BOOLEAN | DEFAULT FALSE | Phone verification status |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| is_staff | BOOLEAN | DEFAULT FALSE | Staff status |
| is_superuser | BOOLEAN | DEFAULT FALSE | Superuser status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on email
- INDEX on role
- INDEX on is_active

#### user_profiles
Extended user profile information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| user_id | BIGINT | FK, UNIQUE | Reference to users |
| gender | VARCHAR(10) | | Gender (male, female, other) |
| address | TEXT | | Full address |
| city | VARCHAR(100) | | City |
| state | VARCHAR(100) | | State |
| postal_code | VARCHAR(20) | | Postal code |
| country | VARCHAR(100) | | Country |
| emergency_contact_name | VARCHAR(200) | | Emergency contact |
| emergency_contact_phone | VARCHAR(20) | | Emergency contact phone |
| blood_group | VARCHAR(5) | | Blood group |
| allergies | TEXT | | Known allergies |
| medical_conditions | TEXT | | Medical conditions |

**Indexes:**
- UNIQUE on user_id

### Website Module

#### pages
CMS pages for the public website.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| title | VARCHAR(200) | NOT NULL | Page title |
| slug | VARCHAR(200) | UNIQUE, NOT NULL | URL slug |
| content | TEXT | NOT NULL | Page content |
| meta_title | VARCHAR(200) | | SEO meta title |
| meta_description | TEXT | | SEO meta description |
| is_published | BOOLEAN | DEFAULT TRUE | Publication status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on slug

### Patients Module

#### patients
Patient information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| user_id | BIGINT | FK, UNIQUE | Reference to users |
| patient_id | VARCHAR(20) | UNIQUE, NOT NULL | Patient ID (PTNXXXXXX) |
| date_of_birth | DATE | NOT NULL | Date of birth |
| gender | VARCHAR(10) | NOT NULL | Gender |
| blood_group | VARCHAR(5) | | Blood group |
| address | TEXT | NOT NULL | Address |
| phone_number | VARCHAR(20) | NOT NULL | Phone number |
| emergency_contact_name | VARCHAR(200) | NOT NULL | Emergency contact |
| emergency_contact_phone | VARCHAR(20) | NOT NULL | Emergency phone |
| insurance_provider | VARCHAR(200) | | Insurance provider |
| insurance_number | VARCHAR(100) | | Insurance number |
| allergies | TEXT | | Allergies |
| chronic_conditions | TEXT | | Chronic conditions |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on user_id
- UNIQUE on patient_id
- INDEX on is_active

#### medical_records
Patient medical records.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| patient_id | BIGINT | FK | Reference to patients |
| doctor_id | BIGINT | FK | Reference to users (doctor) |
| visit_date | TIMESTAMP | NOT NULL | Visit date/time |
| chief_complaint | TEXT | NOT NULL | Chief complaint |
| diagnosis | TEXT | NOT NULL | Diagnosis |
| symptoms | TEXT | | Symptoms |
| treatment | TEXT | | Treatment |
| prescription | TEXT | | Prescription |
| notes | TEXT | | Additional notes |
| follow_up_date | DATE | | Follow-up date |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- INDEX on patient_id
- INDEX on doctor_id
- INDEX on visit_date

#### vital_signs
Patient vital signs.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| patient_id | BIGINT | FK | Reference to patients |
| recorded_by | BIGINT | FK | Reference to users |
| recorded_at | TIMESTAMP | AUTO NOW | Recording timestamp |
| temperature | FLOAT | | Temperature (°C) |
| blood_pressure_systolic | INTEGER | | BP systolic |
| blood_pressure_diastolic | INTEGER | | BP diastolic |
| heart_rate | INTEGER | | Heart rate (bpm) |
| respiratory_rate | INTEGER | | Respiratory rate (bpm) |
| oxygen_saturation | FLOAT | | O2 saturation (%) |
| weight | FLOAT | | Weight (kg) |
| height | FLOAT | | Height (cm) |
| notes | TEXT | | Notes |

**Indexes:**
- INDEX on patient_id
- INDEX on recorded_at

### Doctors Module

#### departments
Hospital departments.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | UNIQUE, NOT NULL | Department name |
| code | VARCHAR(20) | UNIQUE, NOT NULL | Department code |
| description | TEXT | | Description |
| floor | INTEGER | | Floor number |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on name
- UNIQUE on code

#### specializations
Doctor specializations.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | UNIQUE, NOT NULL | Specialization name |
| code | VARCHAR(20) | UNIQUE, NOT NULL | Specialization code |
| description | TEXT | | Description |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on name
- UNIQUE on code

#### doctors
Doctor profiles.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| user_id | BIGINT | FK, UNIQUE | Reference to users |
| doctor_id | VARCHAR(20) | UNIQUE, NOT NULL | Doctor ID (DOCXXXXXX) |
| department_id | BIGINT | FK | Reference to departments |
| license_number | VARCHAR(100) | UNIQUE, NOT NULL | License number |
| qualification | TEXT | NOT NULL | Qualifications |
| experience_years | INTEGER | DEFAULT 0 | Experience in years |
| consultation_fee | DECIMAL(10,2) | DEFAULT 0 | Consultation fee |
| available_from | TIME | | Available from time |
| available_to | TIME | | Available to time |
| status | VARCHAR(20) | DEFAULT 'active' | Status |
| bio | TEXT | | Biography |
| rating | FLOAT | DEFAULT 0.0 | Average rating |
| total_reviews | INTEGER | DEFAULT 0 | Total reviews |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on user_id
- UNIQUE on doctor_id
- UNIQUE on license_number
- INDEX on department_id
- INDEX on status

#### doctor_schedules
Doctor weekly schedules.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| doctor_id | BIGINT | FK | Reference to doctors |
| day_of_week | VARCHAR(10) | NOT NULL | Day of week |
| start_time | TIME | NOT NULL | Start time |
| end_time | TIME | NOT NULL | End time |
| is_available | BOOLEAN | DEFAULT TRUE | Availability |

**Indexes:**
- UNIQUE on (doctor_id, day_of_week)

### Appointments Module

#### appointments
Appointment scheduling.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| appointment_id | VARCHAR(30) | UNIQUE, NOT NULL | Appointment ID |
| patient_id | BIGINT | FK | Reference to patients |
| doctor_id | BIGINT | FK | Reference to doctors |
| appointment_date | TIMESTAMP | NOT NULL | Appointment date/time |
| appointment_type | VARCHAR(20) | NOT NULL | Type |
| status | VARCHAR(20) | DEFAULT 'scheduled' | Status |
| reason | TEXT | NOT NULL | Reason for visit |
| symptoms | TEXT | | Symptoms |
| notes | TEXT | | Notes |
| is_paid | BOOLEAN | DEFAULT FALSE | Payment status |
| cancellation_reason | TEXT | | Cancellation reason |
| cancelled_at | TIMESTAMP | | Cancellation timestamp |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on appointment_id
- INDEX on patient_id
- INDEX on doctor_id
- INDEX on appointment_date
- INDEX on status

#### appointment_feedback
Patient feedback for appointments.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| appointment_id | BIGINT | FK, UNIQUE | Reference to appointments |
| rating | INTEGER | NOT NULL | Rating (1-5) |
| comments | TEXT | | Comments |
| would_recommend | BOOLEAN | DEFAULT TRUE | Would recommend |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |

**Indexes:**
- UNIQUE on appointment_id

### Pharmacy Module

#### medications
Medication inventory.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | NOT NULL | Medication name |
| generic_name | VARCHAR(200) | NOT NULL | Generic name |
| category | VARCHAR(20) | NOT NULL | Category |
| description | TEXT | | Description |
| manufacturer | VARCHAR(200) | NOT NULL | Manufacturer |
| barcode | VARCHAR(100) | UNIQUE, NOT NULL | Barcode |
| strength | VARCHAR(50) | | Strength |
| unit | VARCHAR(20) | DEFAULT 'mg' | Unit |
| stock_quantity | INTEGER | DEFAULT 0 | Stock quantity |
| minimum_stock | INTEGER | DEFAULT 10 | Minimum stock level |
| unit_price | DECIMAL(10,2) | NOT NULL | Unit price |
| selling_price | DECIMAL(10,2) | NOT NULL | Selling price |
| expiry_date | DATE | NOT NULL | Expiry date |
| batch_number | VARCHAR(100) | NOT NULL | Batch number |
| storage_conditions | TEXT | | Storage conditions |
| is_prescription_required | BOOLEAN | DEFAULT TRUE | Rx required |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on barcode
- INDEX on expiry_date
- INDEX on is_active

#### prescriptions
Prescriptions.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| prescription_id | VARCHAR(30) | UNIQUE, NOT NULL | Prescription ID |
| patient_id | BIGINT | FK | Reference to patients |
| doctor_id | BIGINT | FK | Reference to doctors |
| appointment_id | BIGINT | FK | Reference to appointments |
| diagnosis | TEXT | | Diagnosis |
| status | VARCHAR(20) | DEFAULT 'pending' | Status |
| notes | TEXT | | Notes |
| dispensed_by | BIGINT | FK | Reference to users |
| dispensed_at | TIMESTAMP | | Dispensed timestamp |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on prescription_id
- INDEX on patient_id
- INDEX on doctor_id

#### prescription_items
Prescription line items.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| prescription_id | BIGINT | FK | Reference to prescriptions |
| medication_id | BIGINT | FK | Reference to medications |
| dosage | VARCHAR(100) | NOT NULL | Dosage |
| frequency | VARCHAR(100) | NOT NULL | Frequency |
| duration | VARCHAR(100) | NOT NULL | Duration |
| quantity | INTEGER | NOT NULL | Quantity |
| instructions | TEXT | | Instructions |
| is_dispensed | BOOLEAN | DEFAULT FALSE | Dispensed status |

**Indexes:**
- INDEX on prescription_id
- INDEX on medication_id

#### inventory_transactions
Inventory transaction log.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| medication_id | BIGINT | FK | Reference to medications |
| transaction_type | VARCHAR(20) | NOT NULL | Transaction type |
| quantity | INTEGER | NOT NULL | Quantity |
| previous_stock | INTEGER | NOT NULL | Previous stock |
| new_stock | INTEGER | NOT NULL | New stock |
| unit_price | DECIMAL(10,2) | | Unit price |
| total_price | DECIMAL(10,2) | | Total price |
| reference_number | VARCHAR(100) | | Reference number |
| notes | TEXT | | Notes |
| performed_by | BIGINT | FK | Reference to users |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |

**Indexes:**
- INDEX on medication_id
- INDEX on transaction_type
- INDEX on created_at

### Laboratory Module

#### lab_tests
Laboratory test catalog.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | NOT NULL | Test name |
| code | VARCHAR(50) | UNIQUE, NOT NULL | Test code |
| category | VARCHAR(20) | NOT NULL | Category |
| description | TEXT | | Description |
| sample_type | VARCHAR(100) | NOT NULL | Sample type |
| normal_range | TEXT | | Normal range |
| price | DECIMAL(10,2) | NOT NULL | Price |
| preparation_instructions | TEXT | | Preparation instructions |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on code
- INDEX on category

#### lab_requests
Laboratory test requests.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| request_id | VARCHAR(30) | UNIQUE, NOT NULL | Request ID |
| patient_id | BIGINT | FK | Reference to patients |
| doctor_id | BIGINT | FK | Reference to doctors |
| appointment_id | BIGINT | FK | Reference to appointments |
| priority | VARCHAR(20) | DEFAULT 'routine' | Priority |
| status | VARCHAR(20) | DEFAULT 'pending' | Status |
| clinical_notes | TEXT | | Clinical notes |
| requested_at | TIMESTAMP | AUTO NOW | Request timestamp |
| sample_collected_at | TIMESTAMP | | Sample collection timestamp |
| completed_at | TIMESTAMP | | Completion timestamp |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on request_id
- INDEX on patient_id
- INDEX on doctor_id
- INDEX on status
- INDEX on requested_at

#### lab_request_items
Lab request line items.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| lab_request_id | BIGINT | FK | Reference to lab_requests |
| lab_test_id | BIGINT | FK | Reference to lab_tests |
| notes | TEXT | | Notes |

**Indexes:**
- INDEX on lab_request_id
- INDEX on lab_test_id

#### lab_results
Laboratory test results.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| lab_request_item_id | BIGINT | FK, UNIQUE | Reference to lab_request_items |
| result_value | TEXT | NOT NULL | Result value |
| is_abnormal | BOOLEAN | DEFAULT FALSE | Abnormal flag |
| notes | TEXT | | Notes |
| performed_by | BIGINT | FK | Reference to users |
| verified_by | BIGINT | FK | Reference to users |
| verified_at | TIMESTAMP | | Verification timestamp |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on lab_request_item_id

### Billing Module

#### invoices
Billing invoices.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| invoice_number | VARCHAR(30) | UNIQUE, NOT NULL | Invoice number |
| patient_id | BIGINT | FK | Reference to patients |
| appointment_id | BIGINT | FK | Reference to appointments |
| invoice_date | DATE | NOT NULL | Invoice date |
| due_date | DATE | NOT NULL | Due date |
| status | VARCHAR(20) | DEFAULT 'draft' | Status |
| subtotal | DECIMAL(12,2) | DEFAULT 0 | Subtotal |
| tax_amount | DECIMAL(12,2) | DEFAULT 0 | Tax amount |
| discount_amount | DECIMAL(12,2) | DEFAULT 0 | Discount |
| total_amount | DECIMAL(12,2) | DEFAULT 0 | Total amount |
| amount_paid | DECIMAL(12,2) | DEFAULT 0 | Amount paid |
| notes | TEXT | | Notes |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on invoice_number
- INDEX on patient_id
- INDEX on invoice_date
- INDEX on status

#### invoice_items
Invoice line items.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| invoice_id | BIGINT | FK | Reference to invoices |
| description | VARCHAR(500) | NOT NULL | Description |
| quantity | INTEGER | DEFAULT 1 | Quantity |
| unit_price | DECIMAL(10,2) | NOT NULL | Unit price |
| total | DECIMAL(12,2) | NOT NULL | Total |
| item_type | VARCHAR(50) | | Item type |
| reference_id | INTEGER | | Reference ID |

**Indexes:**
- INDEX on invoice_id

#### payments
Payment records.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| payment_id | VARCHAR(30) | UNIQUE, NOT NULL | Payment ID |
| invoice_id | BIGINT | FK | Reference to invoices |
| amount | DECIMAL(12,2) | NOT NULL | Amount |
| payment_method | VARCHAR(20) | NOT NULL | Payment method |
| status | VARCHAR(20) | DEFAULT 'pending' | Status |
| transaction_id | VARCHAR(200) | | Transaction ID |
| payment_date | TIMESTAMP | AUTO NOW | Payment date |
| notes | TEXT | | Notes |
| received_by | BIGINT | FK | Reference to users |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on payment_id
- INDEX on invoice_id
- INDEX on payment_date
- INDEX on status

#### insurance_claims
Insurance claims.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| claim_number | VARCHAR(30) | UNIQUE, NOT NULL | Claim number |
| invoice_id | BIGINT | FK | Reference to invoices |
| patient_id | BIGINT | FK | Reference to patients |
| insurance_provider | VARCHAR(200) | NOT NULL | Insurance provider |
| insurance_number | VARCHAR(100) | NOT NULL | Insurance number |
| claim_amount | DECIMAL(12,2) | NOT NULL | Claim amount |
| approved_amount | DECIMAL(12,2) | | Approved amount |
| status | VARCHAR(20) | DEFAULT 'draft' | Status |
| submitted_date | DATE | | Submission date |
| approved_date | DATE | | Approval date |
| rejection_reason | TEXT | | Rejection reason |
| notes | TEXT | | Notes |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on claim_number
- INDEX on invoice_id
- INDEX on patient_id
- INDEX on status

### Analytics Module

#### reports
Analytics reports.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | NOT NULL | Report name |
| report_type | VARCHAR(20) | NOT NULL | Report type |
| category | VARCHAR(20) | NOT NULL | Category |
| description | TEXT | | Description |
| generated_at | TIMESTAMP | AUTO NOW | Generation timestamp |
| generated_by | BIGINT | FK | Reference to users |
| data | JSON | | Report data |
| file_path | VARCHAR(500) | | File path |

**Indexes:**
- INDEX on report_type
- INDEX on category
- INDEX on generated_at

#### dashboard_widgets
Dashboard widget configurations.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | NOT NULL | Widget name |
| widget_type | VARCHAR(20) | NOT NULL | Widget type |
| title | VARCHAR(200) | NOT NULL | Title |
| description | TEXT | | Description |
| config | JSON | | Configuration |
| position | INTEGER | DEFAULT 0 | Position |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- INDEX on widget_type
- INDEX on position

#### metrics
Custom metrics.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | NOT NULL | Metric name |
| code | VARCHAR(50) | UNIQUE, NOT NULL | Metric code |
| description | TEXT | | Description |
| value | DECIMAL(20,2) | NOT NULL | Value |
| unit | VARCHAR(50) | | Unit |
| recorded_at | TIMESTAMP | AUTO NOW | Recording timestamp |
| category | VARCHAR(100) | | Category |

**Indexes:**
- UNIQUE on code
- INDEX on category
- INDEX on recorded_at

### AI Services Module

#### ai_service_logs
AI service call logs.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| service_type | VARCHAR(50) | NOT NULL | Service type |
| patient_id | BIGINT | FK | Reference to patients |
| user_id | BIGINT | FK | Reference to users |
| request_data | JSON | NOT NULL | Request data |
| response_data | JSON | | Response data |
| status | VARCHAR(20) | DEFAULT 'pending' | Status |
| error_message | TEXT | | Error message |
| processing_time_ms | INTEGER | | Processing time |
| model_used | VARCHAR(100) | | Model used |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |

**Indexes:**
- INDEX on service_type
- INDEX on status
- INDEX on created_at

#### medical_knowledge_base
Medical knowledge base.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| category | VARCHAR(20) | NOT NULL | Category |
| title | VARCHAR(500) | NOT NULL | Title |
| content | TEXT | NOT NULL | Content |
| keywords | TEXT | | Keywords |
| confidence_score | FLOAT | DEFAULT 0.0 | Confidence score |
| source | VARCHAR(200) | | Source |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- INDEX on category
- INDEX on confidence_score

#### ai_model_training
AI model training records.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| model_name | VARCHAR(200) | NOT NULL | Model name |
| model_version | VARCHAR(50) | NOT NULL | Model version |
| training_data_size | INTEGER | NOT NULL | Training data size |
| accuracy | FLOAT | | Accuracy |
| precision | FLOAT | | Precision |
| recall | FLOAT | | Recall |
| f1_score | FLOAT | | F1 score |
| training_time_minutes | INTEGER | NOT NULL | Training time |
| model_path | VARCHAR(500) | NOT NULL | Model path |
| parameters | JSON | | Parameters |
| is_active | BOOLEAN | DEFAULT FALSE | Active status |
| trained_by | BIGINT | FK | Reference to users |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |

**Indexes:**
- INDEX on model_name
- INDEX on is_active

### Notifications Module

#### notifications
In-app notifications.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| recipient_id | BIGINT | FK | Reference to users |
| notification_type | VARCHAR(20) | NOT NULL | Notification type |
| title | VARCHAR(200) | NOT NULL | Title |
| message | TEXT | NOT NULL | Message |
| data | JSON | | Additional data |
| status | VARCHAR(20) | DEFAULT 'unread' | Status |
| priority | VARCHAR(20) | DEFAULT 'medium' | Priority |
| action_url | VARCHAR(500) | | Action URL |
| sent_at | TIMESTAMP | AUTO NOW | Sent timestamp |
| read_at | TIMESTAMP | | Read timestamp |

**Indexes:**
- INDEX on recipient_id
- INDEX on status
- INDEX on sent_at
- COMPOSITE INDEX on (recipient_id, status)

#### notification_templates
Notification templates.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| name | VARCHAR(200) | UNIQUE, NOT NULL | Template name |
| code | VARCHAR(50) | UNIQUE, NOT NULL | Template code |
| subject | VARCHAR(200) | | Subject |
| body | TEXT | NOT NULL | Body |
| channel | VARCHAR(20) | NOT NULL | Channel |
| variables | JSON | | Variables |
| is_active | BOOLEAN | DEFAULT TRUE | Active status |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |
| updated_at | TIMESTAMP | AUTO NOW | Update timestamp |

**Indexes:**
- UNIQUE on name
- UNIQUE on code
- INDEX on channel

#### notification_logs
Notification delivery logs.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| recipient_id | BIGINT | FK | Reference to users |
| template_id | BIGINT | FK | Reference to notification_templates |
| channel | VARCHAR(20) | NOT NULL | Channel |
| recipient_address | VARCHAR(200) | NOT NULL | Recipient address |
| subject | VARCHAR(200) | | Subject |
| content | TEXT | NOT NULL | Content |
| status | VARCHAR(20) | DEFAULT 'pending' | Status |
| error_message | TEXT | | Error message |
| sent_at | TIMESTAMP | | Sent timestamp |
| created_at | TIMESTAMP | AUTO NOW | Creation timestamp |

**Indexes:**
- INDEX on channel
- INDEX on status
- INDEX on created_at

#### notification_preferences
User notification preferences.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | BIGINT | PK, Auto | Primary key |
| user_id | BIGINT | FK, UNIQUE | Reference to users |
| email_notifications | BOOLEAN | DEFAULT TRUE | Email notifications |
| sms_notifications | BOOLEAN | DEFAULT FALSE | SMS notifications |
| push_notifications | BOOLEAN | DEFAULT TRUE | Push notifications |
| in_app_notifications | BOOLEAN | DEFAULT TRUE | In-app notifications |
| appointment_reminders | BOOLEAN | DEFAULT TRUE | Appointment reminders |
| prescription_alerts | BOOLEAN | DEFAULT TRUE | Prescription alerts |
| lab_result_alerts | BOOLEAN | DEFAULT TRUE | Lab result alerts |
| payment_alerts | BOOLEAN | DEFAULT TRUE | Payment alerts |
| marketing_emails | BOOLEAN | DEFAULT FALSE | Marketing emails |

**Indexes:**
- UNIQUE on user_id

## Database Relationships

### One-to-One Relationships
- User ↔ UserProfile
- Patient ↔ User
- Doctor ↔ User
- Appointment ↔ AppointmentFeedback
- LabRequestItem ↔ LabResult

### One-to-Many Relationships
- User → Patient
- User → Doctor
- Patient → MedicalRecords
- Patient → VitalSigns
- Patient → Appointments
- Patient → Prescriptions
- Doctor → Appointments
- Doctor → MedicalRecords
- Doctor → DoctorSchedules
- Department → Doctors
- Specialization → Doctors
- Appointment → AppointmentFeedback
- Medication → PrescriptionItems
- Prescription → PrescriptionItems
- LabTest → LabRequestItems
- LabRequest → LabRequestItems
- Invoice → InvoiceItems
- Invoice → Payments
- Invoice → InsuranceClaims
- User → NotificationPreferences
- NotificationTemplate → NotificationLogs

### Many-to-Many Relationships
- Doctor ↔ Specialization (through doctor.specializations)

## Design Decisions

### 1. Custom User Model
- Extends Django's AbstractUser
- Adds role-based access control
- Supports multiple user types (admin, doctor, nurse, patient, etc.)

### 2. Soft Deletes
- Implemented for critical data (patients, medical records)
- Uses is_active/is_deleted flags
- Preserves data integrity and audit trail

### 3. Timestamps
- All tables include created_at and updated_at
- Automatic timestamp management
- Supports auditing and data tracking

### 4. Indexing Strategy
- Foreign keys indexed for join performance
- Frequently queried fields indexed
- Composite indexes for complex queries
- Unique constraints on business keys

### 5. JSON Fields
- Used for flexible data storage
- Analytics data, configurations, parameters
- Supports schema evolution without migrations

### 6. Audit Trail
- Service logs for AI operations
- Transaction logs for inventory
- Notification delivery logs
- Created/updated timestamps everywhere

## Data Integrity

### Constraints
- Primary keys on all tables
- Foreign key constraints with CASCADE/SET_NULL
- Unique constraints on business identifiers
- NOT NULL constraints on required fields

### Validation
- Model-level validation
- Custom validators for business rules
- Database-level constraints as fallback

## Performance Considerations

### Query Optimization
- select_related for foreign key relationships
- prefetch_related for many-to-many relationships
- Database indexes on frequently queried fields
- Query result caching with Redis

### Partitioning (Future)
- Time-based partitioning for large tables (medical_records, appointments)
- Range partitioning by date ranges
- Improves query performance on large datasets

### Replication (Future)
- Read replicas for reporting queries
- Master for write operations
- Reduces load on primary database

## Backup Strategy

### Backup Types
- Daily full backups
- Hourly transaction log backups
- Point-in-time recovery capability

### Retention Policy
- Daily backups: 30 days
- Weekly backups: 12 weeks
- Monthly backups: 12 months

## Migration Strategy

- Django migrations for schema changes
- Version-controlled migration files
- Rollback capability
- Zero-downtime deployment strategy
