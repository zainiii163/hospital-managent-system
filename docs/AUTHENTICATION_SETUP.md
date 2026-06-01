# Authentication System Setup Guide

This guide will help you set up and configure the enterprise-grade authentication system for the Hospital Management System.

## Prerequisites

- Python 3.8+
- PostgreSQL 12+
- Redis (for caching and Celery)
- Virtual environment

## Installation Steps

### 1. Activate Virtual Environment

```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and configure the following:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=hospital_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@hospital.com

# Redis
REDIS_URL=redis://127.0.0.1:6379/0
CELERY_BROKER_URL=redis://127.0.0.1:6379/0
CELERY_RESULT_BACKEND=redis://127.0.0.1:6379/0

# Site Name
SITE_NAME=Hospital Management System
```

### 4. Run Database Migrations

```bash
python manage.py makemigrations authentication
python manage.py migrate
```

### 5. Create Superuser

```bash
python manage.py createsuperuser
```

### 6. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 7. Start Development Server

```bash
python manage.py runserver
```

## API Endpoints

### Authentication

- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login user
- `POST /api/auth/logout/` - Logout user
- `POST /api/auth/token/refresh/` - Refresh access token

### Password Management

- `POST /api/auth/password/change/` - Change password (authenticated)
- `POST /api/auth/password/reset/` - Request password reset
- `POST /api/auth/password/reset/confirm/<token>/` - Confirm password reset

### Email Verification

- `POST /api/auth/verify-email/<token>/` - Verify email address
- `POST /api/auth/verify-email/resend/` - Resend verification email

### Profile

- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/` - Update user profile

### User Management

- `GET /api/auth/users/` - List all users (admin/receptionist)
- `GET /api/auth/users/<id>/` - Get user details
- `PUT /api/auth/users/<id>/` - Update user
- `DELETE /api/auth/users/<id>/` - Delete user (admin)
- `GET /api/auth/users/me/` - Get current user
- `POST /api/auth/users/<id>/lock/` - Lock user account (admin)
- `POST /api/auth/users/<id>/unlock/` - Unlock user account (admin)

### Sessions

- `GET /api/auth/sessions/` - List user sessions
- `GET /api/auth/sessions/<id>/` - Get session details
- `POST /api/auth/sessions/<id>/revoke/` - Revoke session
- `POST /api/auth/sessions/revoke_all/` - Revoke all sessions except current

### Devices

- `GET /api/auth/devices/` - List user devices
- `GET /api/auth/devices/<id>/` - Get device details
- `POST /api/auth/devices/<id>/trust/` - Mark device as trusted
- `POST /api/auth/devices/<id>/untrust/` - Unmark device as trusted

### Audit Logs

- `GET /api/auth/audit-logs/` - List audit logs (admin only)
- `GET /api/auth/audit-logs/<id>/` - Get audit log details

## Frontend Pages

- `/auth/login/` - Login page
- `/auth/register/` - Registration page
- `/auth/password-reset/` - Password reset page

## User Roles

The system supports the following roles:

1. **Admin** - Full system access
2. **Doctor** - Medical staff access
3. **Receptionist** - Front desk operations
4. **Pharmacist** - Pharmacy operations
5. **Lab Staff** - Laboratory operations
6. **Patient** - Personal health record access

## Security Features

### Account Lockout
- Accounts are locked after 5 failed login attempts
- Lock duration: 30 minutes (configurable)
- Automatic unlock after lock duration expires

### Password Policy
- Minimum length: 8 characters
- Requires uppercase letter
- Requires lowercase letter
- Requires digit
- Requires special character

### Session Management
- Session expiration: 7 days
- Session tracking across devices
- Ability to revoke specific or all sessions

### Device Tracking
- Automatic device detection
- Trusted device support
- Device history tracking

### Audit Logging
- All authentication actions logged
- IP address and user agent tracking
- Audit log retention: 90 days (configurable)

## Email Templates

Email templates are located in `templates/authentication/email/`:
- `verify_email.html` - Email verification
- `password_reset.html` - Password reset

## Configuration Options

All authentication settings can be configured in `config/settings/base.py`:

```python
# Account Lockout
MAX_LOGIN_ATTEMPTS = 5
ACCOUNT_LOCKOUT_DURATION = 30  # minutes

# Password Policy
PASSWORD_MIN_LENGTH = 8
PASSWORD_REQUIRE_UPPERCASE = True
PASSWORD_REQUIRE_LOWERCASE = True
PASSWORD_REQUIRE_DIGIT = True
PASSWORD_REQUIRE_SPECIAL = True

# JWT Settings
SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(minutes=60),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
}

# Email Verification
EMAIL_VERIFICATION_REQUIRED = True
EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS = 24

# Password Reset
PASSWORD_RESET_TOKEN_EXPIRE_HOURS = 1

# Device Tracking
DEVICE_TRACKING_ENABLED = True
TRUSTED_DEVICE_DAYS = 30

# Audit Log
AUDIT_LOG_ENABLED = True
AUDIT_LOG_RETENTION_DAYS = 90
```

## Testing the System

### 1. Register a New User

```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "first_name": "Test",
    "last_name": "User",
    "password": "SecurePass123!",
    "password_confirm": "SecurePass123!",
    "role": "patient"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!"
  }'
```

### 3. Access Protected Endpoint

```bash
curl -X GET http://localhost:8000/api/auth/users/me/ \
  -H "Authorization: Bearer <access_token>"
```

## Celery Tasks (Optional)

For production, set up Celery beat for periodic tasks:

```python
# celery.py
from celery import Celery
from celery.schedules import crontab

app = Celery('hospital')

app.conf.beat_schedule = {
    'cleanup-expired-sessions': {
        'task': 'apps.authentication.tasks.cleanup_expired_sessions',
        'schedule': crontab(hour=0, minute=0),  # Daily at midnight
    },
    'cleanup-old-audit-logs': {
        'task': 'apps.authentication.tasks.cleanup_old_audit_logs',
        'schedule': crontab(hour=0, minute=0, day_of_week=0),  # Weekly
    },
}
```

## Troubleshooting

### Migration Issues

If you encounter migration errors:

```bash
python manage.py makemigrations authentication --empty
python manage.py migrate
```

### Email Not Sending

Check your email configuration in `.env` and ensure your email provider allows SMTP access.

### Static Files Not Loading

Run `python manage.py collectstatic --noinput` and ensure `STATIC_ROOT` is properly configured.

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in `.env`
2. Configure `ALLOWED_HOSTS` with your domain
3. Set `SESSION_COOKIE_SECURE = True`
4. Set `CSRF_COOKIE_SECURE = True`
5. Use HTTPS
6. Configure PostgreSQL for production
7. Set up Redis for production
8. Configure Celery for background tasks
9. Set up proper logging
10. Configure monitoring (Sentry, etc.)

## Support

For issues or questions, refer to the main project README or contact the development team.
