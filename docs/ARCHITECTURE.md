# Hospital Management System - Architecture Documentation

## Overview

This document describes the architecture of the AI-Powered Hospital Management System, a production-grade web platform built with Django, PostgreSQL, and modern best practices.

## System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Client Layer                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
│  │   Web    │  │  Mobile  │  │   API    │  │  Admin   │  │
│  │  (BS5)   │  │   App    │  │ Clients  │  │  Panel   │  │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                  API Gateway Layer                           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Nginx Reverse Proxy (Production)              │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Application Layer                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │            Django REST Framework                       │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐            │  │
│  │  │ Views    │  │Services  │  │Repositor │            │  │
│  │  └──────────┘  └──────────┘  └──────────┘            │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Business Logic Layer                       │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │  AI/ML     │  │  Workflow  │  │ Validation │           │
│  │  Services  │  │  Engine    │  │   Logic    │           │
│  └────────────┘  └────────────┘  └────────────┘           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Data Access Layer                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              ORM (Django ORM)                         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Data Storage Layer                         │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐           │
│  │ PostgreSQL │  │   Redis    │  │  S3/Cloud  │           │
│  │  (Primary) │  │  (Cache)   │  │  Storage   │           │
│  └────────────┘  └────────────┘  └────────────┘           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Background Tasks                           │
│  ┌────────────┐  ┌────────────┐                           │
│  │  Celery    │  │   Flower   │                           │
│  │  Workers   │  │  Monitor   │                           │
│  └────────────┘  └────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

## Architectural Patterns

### 1. Layered Architecture

The system follows a clean layered architecture:

- **Presentation Layer**: Django views, serializers, and API endpoints
- **Business Logic Layer**: Service classes containing business rules
- **Data Access Layer**: Repository pattern for database operations
- **Data Layer**: PostgreSQL database with Django ORM

### 2. Service Layer Pattern

Service classes encapsulate business logic and coordinate between repositories:

```python
# Example service layer
class PatientService(BaseService[Patient]):
    def __init__(self):
        super().__init__(Patient)
        self.repository = PatientRepository()
    
    def register_patient(self, data):
        # Business logic for patient registration
        patient = self.create(**data)
        # Send welcome notification
        # Create medical record
        return patient
```

### 3. Repository Pattern

Repositories provide an abstraction for data access:

```python
# Example repository
class PatientRepository(BaseRepository[Patient]):
    def get_active_patients(self):
        return self.get_all(filters={'is_active': True})
    
    def search_by_name(self, query):
        return self.search(['user__first_name', 'user__last_name'], query)
```

### 4. API-First Design

All functionality is exposed via RESTful APIs with:
- Consistent URL structure
- Standard HTTP methods
- OpenAPI/Swagger documentation
- Version support

## Application Structure

### Modular App Architecture

The system is divided into 12 independent, reusable Django apps:

| App | Responsibility | Key Models |
|-----|---------------|------------|
| **authentication** | User management & JWT auth | User, UserProfile |
| **website** | Public-facing website | Page, ContactMessage |
| **patients** | Patient management | Patient, MedicalRecord, VitalSigns |
| **doctors** | Doctor/staff management | Doctor, Department, Specialization |
| **appointments** | Appointment scheduling | Appointment, AppointmentFeedback |
| **pharmacy** | Pharmacy & inventory | Medication, Prescription, InventoryTransaction |
| **laboratory** | Lab tests & results | LabTest, LabRequest, LabResult |
| **billing** | Billing & insurance | Invoice, Payment, InsuranceClaim |
| **analytics** | Analytics & reporting | Report, DashboardWidget, Metric |
| **ai_services** | AI-powered services | AIServiceLog, MedicalKnowledgeBase |
| **notifications** | Notification system | Notification, NotificationTemplate |

### Core Components

```
core/
├── middleware/          # Custom middleware
│   ├── request_logging.py
│   └── timing.py
├── permissions/         # Custom permissions
│   └── base.py
├── serializers/         # Base serializers
│   └── base.py
├── pagination/          # Custom pagination
│   └── custom.py
├── exceptions/          # Custom exceptions
│   └── custom.py
├── validators/          # Custom validators
│   └── custom.py
├── decorators/          # Custom decorators
│   └── custom.py
└── utils/              # Utility functions
    └── helpers.py
```

## Data Flow

### Request Flow

1. **Client Request** → Nginx (Production) or Direct (Dev)
2. **Middleware Processing**:
   - Request logging
   - Timing measurement
   - Authentication (JWT)
   - CORS handling
3. **View Layer** → Validates request, calls service
4. **Service Layer** → Business logic, calls repository
5. **Repository Layer** → Database operations
6. **Response** → Serialized and returned

### Async Task Flow

1. **Trigger** → View creates Celery task
2. **Queue** → Task added to Redis queue
3. **Worker** → Celery worker picks up task
4. **Execution** → Task executes business logic
5. **Result** → Result stored in Redis
6. **Notification** → Optional notification sent

## Technology Stack

### Backend
- **Framework**: Django 5.x with Django REST Framework 3.14
- **Language**: Python 3.11+
- **Database**: PostgreSQL 15+
- **Cache/Queue**: Redis 7+
- **Task Queue**: Celery with Redis broker
- **API Documentation**: drf-spectacular (OpenAPI 3.0)

### Frontend
- **UI Framework**: Bootstrap 5
- **Template Engine**: Django Templates
- **Static Files**: Whitenoise (Production)

### DevOps
- **Containerization**: Docker & Docker Compose
- **Web Server**: Gunicorn (Production)
- **Reverse Proxy**: Nginx (Production)
- **Monitoring**: Flower (Celery), Sentry (Error tracking)

### AI/ML
- **AI Framework**: OpenAI GPT-4, LangChain
- **ML Library**: scikit-learn, PyTorch
- **Data Processing**: pandas, numpy

## Scalability Strategy

### Horizontal Scaling
- Stateless application servers
- Load balancer (Nginx)
- Database read replicas (future)
- Redis clustering (future)

### Vertical Scaling
- Configurable worker processes
- Database connection pooling
- Optimized queries with select_related/prefetch_related

### Caching Strategy
- Redis for session storage
- Redis for query result caching
- CDN for static assets (future)

## Security Architecture

### Authentication & Authorization
- JWT-based stateless authentication
- Role-based access control (RBAC)
- Permission classes at view level
- Custom permissions for business logic

### Data Security
- Encrypted data at rest (PostgreSQL)
- TLS/SSL in transit (Production)
- Input validation and sanitization
- SQL injection prevention (ORM)
- XSS protection

### API Security
- Rate limiting (django-ratelimit)
- CORS configuration
- CSRF protection
- Security headers (django-secure)

## Performance Optimization

### Database Optimization
- Database indexes on frequently queried fields
- Query optimization with select_related/prefetch_related
- Connection pooling (django-db-geventpool)
- Database query caching

### Application Optimization
- Redis caching for frequently accessed data
- Async task processing with Celery
- Efficient pagination
- Lazy loading of related objects

### Frontend Optimization
- Static file compression (Whitenoise)
- CDN for static assets (future)
- Client-side caching headers

## Monitoring & Logging

### Logging Strategy
- Structured logging with JSON format
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Request/response logging middleware
- Error tracking with Sentry (Production)
- Log rotation for disk management

### Monitoring
- Application performance monitoring
- Celery task monitoring with Flower
- Database performance monitoring
- Health checks for all services

## Deployment Architecture

### Development Environment
```
Docker Compose
├── PostgreSQL (local)
├── Redis (local)
├── Django (runserver)
├── Celery Worker
├── Celery Beat
└── Flower
```

### Production Environment
```
Docker Compose
├── PostgreSQL (persistent volume)
├── Redis (persistent volume)
├── Django (Gunicorn - 4 workers)
├── Celery Worker (4 workers)
├── Celery Beat
├── Flower
└── Nginx (reverse proxy + SSL)
```

## Configuration Management

### Settings Structure
- **base.py**: Common settings for all environments
- **development.py**: Development-specific settings
- **production.py**: Production-specific settings
- **test.py**: Test-specific settings

### Environment Variables
All sensitive configuration stored in environment variables:
- Database credentials
- API keys (OpenAI, SMS, etc.)
- Secret keys
- Email configuration

## Testing Strategy

### Unit Tests
- Model tests
- Serializer tests
- Service layer tests
- Repository tests

### Integration Tests
- API endpoint tests
- Workflow tests
- Database integration tests

### End-to-End Tests
- User journey tests
- Cross-app functionality tests

## Future Enhancements

### Planned Features
- Real-time notifications with WebSockets
- Mobile API for native apps
- Advanced analytics with data warehouse
- ML model training pipeline
- Integration with external healthcare systems
- Telemedicine features
- Patient portal with self-service

### Scalability Improvements
- Microservices architecture migration
- Event-driven architecture with message broker
- GraphQL API alternative
- Database sharding for large-scale deployment
