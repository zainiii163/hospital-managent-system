# Hospital Management System - AI Powered

A production-grade, scalable hospital management platform built with Django, PostgreSQL, and AI integration.

## 🏥 Features

Each module is role-aware and backed by real database records. AI features use the **OpenAI API** with live patient data from PostgreSQL/SQLite — not mock responses.

| Module | Description | Primary Users |
|--------|-------------|---------------|
| **Patient Management** | Patient records, medical history, vitals, allergies, treatment tracking | Admin, Doctor, Receptionist, Patient |
| **Doctor Management** | Staff scheduling, specializations, availability, performance analytics | Admin, Doctor, Receptionist |
| **Appointment System** | Booking, queue management, **AI-powered slot recommendations** from real availability | Admin, Doctor, Receptionist, Patient |
| **Pharmacy** | Inventory, prescriptions, dispensing, stock alerts, drug catalog | Admin, Pharmacist, Doctor |
| **Laboratory** | Test catalog, sample collection, results, EHR integration | Admin, Lab Staff, Doctor |
| **Billing** | Invoices, insurance claims, payments, receipts | Admin, Receptionist, Patient |
| **Analytics** | Dashboards, revenue reports, appointment trends | Admin, Receptionist |
| **AI Services** | Symptom checker, treatment recommendations, risk assessment, report analysis, chatbot | Doctor, Patient, Admin |
| **Notifications** | Email, SMS, and in-app alerts for appointments and critical events | All roles |
| **Authentication** | JWT + session auth, strict RBAC, 2FA (TOTP), audit logs, login IP tracking | All roles |

## 👤 User Roles & Login

Run the seed command to create all users with sample data:

```bash
python manage.py seed_hospital_data
# or: python manage.py create_test_users
```

| Role | Email | Password | Dashboard URL |
|------|-------|----------|---------------|
| **Admin** | admin@hospital.com | Admin123 | `/admin-dashboard/` |
| **Doctor** | doctor@hospital.com | Doctor123 | `/doctor/dashboard/` |
| **Patient** | patient@hospital.com | Patient123 | `/patient/dashboard/` |
| **Receptionist** | receptionist@hospital.com | Reception123 | `/admin-dashboard/receptionist/` |
| **Pharmacist** | pharmacist@hospital.com | Pharmacist123 | `/pharmacy/dashboard/` |
| **Lab Staff** | labstaff@hospital.com | LabStaff123 | `/laboratory/` |

All seeded users have verified emails and can log in immediately at `/login/`.

Public registration at `/register/` creates **patient accounts only**. Staff roles are assigned by an admin via **Staff Management** (`/admin-dashboard/staff/`).

> **First-time setup:** If migrations fail due to an old database, delete `db.sqlite3` and run:
> ```bash
> python manage.py migrate
> python manage.py sync_role_groups
> python manage.py seed_hospital_data
> ```

### Sample Data Included

The seed command creates linked records so every module has real data to work with:

- **Patient** John Doe (`PAT001`) with vitals, allergies, and chronic conditions
- **Doctor** Dr. Sarah Smith (`DOC001`) with weekly schedule (Mon–Fri 9:00–17:00)
- **Appointment**, medical record, pharmacy prescription, lab request, and invoice

## 🔐 Role-Based Access Control (RBAC)

Access is enforced at **three layers** — unauthorized users cannot reach modules by URL manipulation or direct API calls.

| Layer | Location | What it does |
|-------|----------|--------------|
| **Middleware** | `apps/authentication/middleware.py` | Blocks wrong-role access to dashboard URLs and `/api/*` routes |
| **DRF permissions** | `apps/authentication/permissions.py` | Per-endpoint role checks on all domain APIs |
| **Queryset filtering** | `apps/authentication/queryset_filters.py` | Doctors see assigned patients; patients see only their own data |

### Role dashboards & sidebar menus

Each role gets a dedicated dashboard and sidebar generated from a central config:

```python
# apps/authentication/role_menus.py
ROLE_MENUS = {
    "admin": [...],
    "doctor": [...],
    "patient": [...],
    ...
}
```

| Role | Dashboard | Key modules |
|------|-----------|-------------|
| **Admin** | `/admin-dashboard/` | Full system: patients, doctors, billing, pharmacy, lab, analytics, AI logs, staff management |
| **Doctor** | `/doctor/dashboard/` | Appointments, patients, records, prescriptions, lab requests, schedule, AI assistant |
| **Patient** | `/patient/dashboard/` | Profile, appointments, medical history, lab results, prescriptions, billing (read-only where noted) |
| **Receptionist** | `/admin-dashboard/receptionist/` | Registration, appointments, patient lookup, billing (create only, no refunds) |
| **Pharmacist** | `/pharmacy/dashboard/` | Inventory, stock, prescription fulfillment, expiry alerts |
| **Lab Staff** | `/laboratory/` | Test orders, sample collection, results upload, test catalog |

### Patient portal pages

| URL | Page |
|-----|------|
| `/patient/dashboard/` | Overview |
| `/patient/appointments/` | All appointments |
| `/patient/reports/` | Medical history & timeline (read-only) |
| `/patient/lab-results/` | Completed lab results (read-only) |
| `/patient/prescriptions/` | Active & past prescriptions (read-only) |
| `/patient/billing/` | Invoices & payments |
| `/patient/profile/` | Editable profile |

### Key RBAC files

```
apps/authentication/
├── role_menus.py          # Centralized sidebar menu config (ROLE_MENUS)
├── role_access.py         # API & frontend route → allowed roles
├── role_permissions.py    # Django Groups ↔ role permission mapping
├── queryset_filters.py    # Role-scoped API querysets
├── permissions.py         # DRF permission classes (IsAdmin, IsDoctor, …)
├── middleware.py          # RoleBasedAccessMiddleware + session tracking
└── audit_utils.py         # Login, IP, and record-access audit logging
```

### Sync Django Groups after deploy

```bash
python manage.py sync_role_groups
```

Creates six groups (Hospital Admin, Doctor, Patient, etc.) with fine-grained module permissions. Groups auto-sync when users are created or roles change.

## 🤖 AI Services (Real OpenAI Integration)

AI endpoints require a valid OpenAI API key. Set in `.env`:

```env
OPENAI_API_KEY=sk-your-real-openai-key
AI_MODEL=gpt-4o
```

When you pass `patient_id` (e.g. `PAT001` or `1`), the system loads **real patient data** from the database — vitals, allergies, medical history, prescriptions — and sends it to OpenAI for analysis. All requests and responses are logged in `AIServiceLog`.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/ai-services/api/symptom-checker/` | POST | AI diagnosis assistance with optional `patient_id` |
| `/api/ai-services/api/treatment/` | POST | Treatment recommendations using real patient context |
| `/api/ai-services/api/risk-assessment/` | POST | Risk prediction from DB patient records |
| `/api/ai-services/api/reports/upload/` | POST | Medical report upload & analysis |
| `/api/ai-services/api/chatbot/message/` | POST | Healthcare chatbot |
| `/api/appointments/ai-schedule/` | POST | AI ranks **real available slots** from doctor schedules |

Example — symptom check with real patient data:

```bash
curl -X POST http://localhost:8000/api/ai-services/api/symptom-checker/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"symptoms": "headache and dizziness", "patient_id": "PAT001"}'
```

Example — AI appointment scheduling:

```bash
curl -X POST http://localhost:8000/api/appointments/ai-schedule/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"symptoms": "chest pain", "reason": "Cardiology consult", "patient_id": "PAT001", "urgency": "urgent"}'
```

## 🏗️ Architecture

- **Framework**: Django 5.x with Django REST Framework
- **Database**: PostgreSQL 15+
- **Caching**: Redis
- **Queue**: Celery with Redis broker
- **Frontend**: Bootstrap 5 with Django templates
- **API**: RESTful API with OpenAPI/Swagger documentation
- **Authentication**: JWT with refresh tokens
- **Containerization**: Docker & Docker Compose

## 📁 Project Structure

```
hospital_management/
├── apps/                          # Django applications
│   ├── authentication/           # Auth, RBAC, 2FA, audit logs
│   ├── dashboard/                # Role-based dashboards & admin views
│   ├── website/                  # Public-facing website
│   ├── patients/                 # Patient management + portal pages
│   ├── doctors/                  # Doctor/staff management
│   ├── appointments/             # Appointment scheduling
│   ├── pharmacy/                 # Pharmacy & inventory
│   ├── laboratory/               # Lab tests & results
│   ├── billing/                  # Billing & insurance
│   ├── analytics/                # Analytics & reporting
│   ├── ai_services/              # AI-powered services
│   └── notifications/            # Notification engine + Celery tasks
├── config/                       # Project configuration
│   ├── settings/                 # Split settings
│   ├── urls.py                   # Main URL configuration
│   ├── wsgi.py                   # WSGI configuration
│   └── asgi.py                   # ASGI configuration
├── core/                         # Core utilities & base classes
│   ├── middleware/               # Custom middleware
│   ├── permissions/              # Custom permissions
│   ├── serializers/              # Base serializers
│   ├── pagination/               # Custom pagination
│   ├── exceptions/               # Custom exceptions
│   ├── validators/               # Custom validators
│   ├── decorators/               # Custom decorators
│   └── utils/                    # Utility functions
├── services/                     # Business logic layer
│   ├── base.py                   # Base service class
│   └── ...                       # App-specific services
├── repositories/                 # Data access layer
│   ├── base.py                   # Base repository class
│   └── ...                       # App-specific repositories
├── static/                       # Static files
├── media/                        # Media files
├── locale/                       # Internationalization
├── logs/                         # Application logs
├── tests/                        # Test suites
├── docs/                         # Documentation
├── scripts/                      # Utility scripts
├── docker/                       # Docker configurations
├── .env.example                  # Environment template
├── .env.development              # Development environment
├── .env.production               # Production environment
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── docker-compose.prod.yml
├── requirements.txt
├── requirements-dev.txt
└── manage.py
```

## 🚀 How to Run the Project

### Prerequisites

| Tool | Required for | Version |
|------|--------------|---------|
| **Python** | Local development | 3.11+ |
| **pip / venv** | Local development | — |
| **Docker & Docker Compose** | Containerized setup | — |
| **PostgreSQL** | Docker / production | 15+ |
| **Redis** | Celery, caching (optional for basic local UI) | 7+ |

---

### Option A — Local development (recommended for quick start)

Uses **SQLite** by default (`config/settings/development.py`). No Docker required.

**1. Clone and enter the project**
```bash
git clone <repository-url>
cd "hospital management system"
```

**2. Create and activate a virtual environment**

Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

macOS / Linux:
```bash
python -m venv venv
source venv/bin/activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Environment file (optional)**

Copy and edit if you need AI or email settings:
```bash
cp .env.example .env
```

For local dev, `manage.py` already uses `config.settings.development`. Add your OpenAI key to `.env` only if you want AI features:
```env
OPENAI_API_KEY=sk-your-key
AI_MODEL=gpt-4o
```

**5. Database setup**
```bash
python manage.py migrate
python manage.py sync_role_groups
python manage.py seed_hospital_data
```

**6. Run the development server**
```bash
python manage.py runserver
```
python manage.py runserver
```

**7. Open in browser**

| URL | Purpose |
|-----|---------|
| http://127.0.0.1:8000/ | Public website |
| http://127.0.0.1:8000/login/ | Login (use seeded accounts below) |
| http://127.0.0.1:8000/admin/ | Django admin |
| http://127.0.0.1:8000/api/docs/ | Swagger API docs |

**8. (Optional) Background services**

Redis + Celery for scheduled notifications:
```bash
# Terminal 2 — Celery worker
celery -A config worker -l info

# Terminal 3 — Celery beat (scheduled tasks)
celery -A config beat -l info
```

Or run notifications once without Celery:
```bash
python manage.py run_notifications
```

> **Fresh database:** If migrations fail, delete `db.sqlite3` and repeat step 5.

---

### Option B — Docker Compose (full stack)

Runs **PostgreSQL**, **Redis**, and the web app together.

**1. Clone and configure**
```bash
git clone <repository-url>
cd "hospital management system"
cp .env.example .env
# Edit .env — set DB_PASSWORD, SECRET_KEY, etc.
```

**2. Start all services**
```bash
docker-compose up -d
```

**3. Initialize the database**
```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python manage.py sync_role_groups
docker-compose exec web python manage.py seed_hospital_data
```

**4. (Optional) Create Django superuser**
```bash
docker-compose exec web python manage.py createsuperuser
```

**5. (Optional) Start Celery**
```bash
docker-compose exec web celery -A config worker -l info
docker-compose exec web celery -A config beat -l info
```

**6. Access the application**

| URL | Purpose |
|-----|---------|
| http://localhost:8000/ | Web application |
| http://localhost:8000/api/ | REST API |
| http://localhost:8000/admin/ | Django admin |
| http://localhost:8000/api/docs/ | API documentation |

**Useful Docker commands**
```bash
docker-compose logs -f web      # View app logs
docker-compose down             # Stop all services
docker-compose up -d --build    # Rebuild after code changes
```

---

### Stop the project

| Method | Command |
|--------|---------|
| Local server | `Ctrl+C` in the terminal running `runserver` |
| Docker | `docker-compose down` |
| Celery | `Ctrl+C` in worker/beat terminals |

## 🔧 Configuration

### Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DJANGO_SETTINGS_MODULE`: Settings module to use
- `SECRET_KEY`: Django secret key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `JWT_SECRET_KEY`: JWT signing key
- `OPENAI_API_KEY`: **Required** for AI features (real OpenAI API key)
- `AI_MODEL`: OpenAI model (default: `gpt-4`, recommended: `gpt-4o`)
- `CELERY_BROKER_URL`: Redis URL for Celery (default: `redis://127.0.0.1:6379/0`)
- `REDIS_URL`: Redis URL for caching

## 🔔 Notifications

The smart notification engine sends appointment reminders, abnormal lab alerts, and prescription refill notices.

**Scheduled via Celery Beat** (hourly full run, plus targeted jobs at 8 AM/8 PM and 9:30 AM):

```bash
celery -A config worker -l info
celery -A config beat -l info
```

**Manual run** (no Celery required):

```bash
python manage.py run_notifications
```

## 🛠️ Management Commands

| Command | Description |
|---------|-------------|
| `python manage.py seed_hospital_data` | Seed all roles, patients, appointments, and sample records |
| `python manage.py create_test_users` | Create test users only |
| `python manage.py sync_role_groups` | Create/update Django Groups and role permissions |
| `python manage.py run_notifications` | Run notification engine (reminders, lab alerts, refills) |

## 📚 Documentation

- [Architecture Documentation](docs/ARCHITECTURE.md)
- [Database Design](docs/DATABASE_DESIGN.md)
- [API Documentation](docs/API_STRATEGY.md)
- [Security Best Practices](docs/SECURITY.md)
- [Deployment Guide](docs/DEPLOYMENT.md)

## 🧪 Testing

```bash
# Run all tests
docker-compose exec web python manage.py test

# Run with coverage
docker-compose exec web coverage run --source='.' manage.py test
docker-compose exec web coverage report
```

## 📊 API Endpoints

### Authentication
- `POST /api/auth/api/login/` - User login (JWT)
- `POST /api/auth/api/register/` - Register patient account
- `POST /api/auth/api/token/refresh/` - Refresh JWT token
- `POST /api/auth/api/logout/` - User logout

**Browser login (HTML):** `GET/POST /login/` — not `/api/auth/login/`

### Patients
- `GET /api/patients/` - List patients
- `POST /api/patients/` - Create patient
- `GET /api/patients/{id}/` - Retrieve patient
- `PUT /api/patients/{id}/` - Update patient
- `DELETE /api/patients/{id}/` - Delete patient

### Doctors
- `GET /api/doctors/` - List doctors
- `POST /api/doctors/` - Create doctor
- `GET /api/doctors/{id}/` - Retrieve doctor
- `PUT /api/doctors/{id}/` - Update doctor

### Appointments
- `GET /api/appointments/appointments/` - List appointments
- `POST /api/appointments/appointments/` - Create appointment
- `GET /api/appointments/appointments/{id}/` - Retrieve appointment
- `PUT /api/appointments/appointments/{id}/` - Update appointment
- `DELETE /api/appointments/appointments/{id}/` - Cancel appointment
- `POST /api/appointments/ai-schedule/` - AI-powered slot recommendations (real availability)

### AI Services
- `POST /api/ai-services/api/symptom-checker/` - AI diagnosis (pass `patient_id` for real data)
- `POST /api/ai-services/api/treatment/` - Treatment recommendations
- `POST /api/ai-services/api/risk-assessment/` - Risk prediction
- `POST /api/ai-services/api/reports/upload/` - Medical report analysis
- `POST /api/ai-services/api/chatbot/message/` - Healthcare chatbot

## 🔐 Security

- **JWT + session authentication** with role claims
- **Strict RBAC** — middleware, DRF permissions, and queryset scoping on every module
- **Two-factor authentication (TOTP)** — enable in Dashboard → Settings, or at `/two-factor/setup/`
- **Audit logging** — login success/failure, new-IP alerts, patient record access, AI usage
- **Account lockout** after repeated failed logins
- **Login IP tracking** on the User model
- **Patient-only public registration** — staff roles assigned by admin
- **Django Groups** with module-level permissions synced per role
- Encrypted data at rest
- HTTPS only in production
- Rate limiting
- SQL injection prevention
- XSS protection
- CSRF protection

### Enable 2FA

1. Log in → **Dashboard Settings** → **Enable 2FA**
2. Scan the QR code with Google Authenticator, Authy, or similar
3. Enter the 6-digit code to confirm
4. On next login, enter your password then the TOTP code at `/two-factor/verify/`

## 📈 Performance

- Database query optimization
- Redis caching
- Celery for async tasks and scheduled notifications
- Database connection pooling
- CDN for static assets
- Gzip compression

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📄 License

Proprietary - All rights reserved

## 👥 Team

- Development Team
- Medical Advisory Board
- AI Research Team

## 📞 Support

For support, email support@hospital.com or create an issue in the repository.
