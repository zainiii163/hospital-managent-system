# API Strategy - Hospital Management System

## Overview

This document outlines the API strategy for the Hospital Management System, including design principles, endpoint structure, authentication, versioning, and best practices.

## API Design Principles

### 1. RESTful Architecture
- Resource-based URLs
- Standard HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Stateless communication
- HATEOAS principles where applicable

### 2. Consistency
- Consistent naming conventions
- Standard response formats
- Uniform error handling
- Predictable URL patterns

### 3. Performance
- Efficient pagination
- Selective field loading
- Caching strategies
- Optimized queries

### 4. Security
- JWT-based authentication
- Role-based access control
- Rate limiting
- Input validation

## API Structure

### Base URL
```
Development: http://localhost:8000/api/
Production: https://api.hospital.com/v1/
```

### URL Structure
```
/api/{version}/{resource}/{id}/{nested-resource}/{nested-id}/
```

### Versioning Strategy
- URL-based versioning: `/api/v1/`, `/api/v2/`
- Backward compatibility maintained for at least 2 major versions
- Deprecation warnings in headers for old versions

## Authentication

### JWT Token Flow

```
1. POST /api/auth/login/
   Request: { "email": "user@example.com", "password": "password" }
   Response: { "access": "jwt_token", "refresh": "refresh_token", "user": {...} }

2. Use access token in Authorization header
   Header: Authorization: Bearer <access_token>

3. Refresh expired token
   POST /api/auth/refresh/
   Request: { "refresh": "refresh_token" }
   Response: { "access": "new_access_token" }

4. Logout (blacklist refresh token)
   POST /api/auth/logout/
   Request: { "refresh": "refresh_token" }
```

### Token Configuration
- Access Token Lifetime: 60 minutes
- Refresh Token Lifetime: 7 days
- Token Rotation: Enabled
- Blacklist on Rotation: Enabled

## API Endpoints

### Authentication Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/login/` | User login | No |
| POST | `/api/auth/refresh/` | Refresh access token | No |
| POST | `/api/auth/logout/` | User logout | Yes |
| POST | `/api/auth/register/` | User registration | No |
| GET | `/api/auth/profile/` | Get user profile | Yes |
| PUT | `/api/auth/profile/` | Update user profile | Yes |

### Patient Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/patients/` | List patients | Yes |
| POST | `/api/patients/` | Create patient | Yes |
| GET | `/api/patients/{id}/` | Get patient details | Yes |
| PUT | `/api/patients/{id}/` | Update patient | Yes |
| DELETE | `/api/patients/{id}/` | Delete patient | Yes |
| GET | `/api/patients/{id}/dashboard/` | Patient dashboard | Yes |
| GET | `/api/patients/medical-records/` | List medical records | Yes |
| POST | `/api/patients/medical-records/` | Create medical record | Yes |
| GET | `/api/patients/medical-records/{id}/` | Get medical record | Yes |
| PUT | `/api/patients/medical-records/{id}/` | Update medical record | Yes |
| GET | `/api/patients/vital-signs/` | List vital signs | Yes |
| POST | `/api/patients/vital-signs/` | Create vital signs | Yes |

### Doctor Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/doctors/` | List doctors | Yes |
| POST | `/api/doctors/` | Create doctor | Yes |
| GET | `/api/doctors/{id}/` | Get doctor details | Yes |
| PUT | `/api/doctors/{id}/` | Update doctor | Yes |
| GET | `/api/doctors/departments/` | List departments | Yes |
| POST | `/api/doctors/departments/` | Create department | Yes |
| GET | `/api/doctors/specializations/` | List specializations | Yes |
| POST | `/api/doctors/specializations/` | Create specialization | Yes |
| GET | `/api/doctors/schedules/` | List doctor schedules | Yes |
| POST | `/api/doctors/schedules/` | Create schedule | Yes |

### Appointment Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/appointments/` | List appointments | Yes |
| POST | `/api/appointments/` | Create appointment | Yes |
| GET | `/api/appointments/{id}/` | Get appointment details | Yes |
| PUT | `/api/appointments/{id}/` | Update appointment | Yes |
| DELETE | `/api/appointments/{id}/` | Cancel appointment | Yes |
| POST | `/api/appointments/{id}/cancel/` | Cancel appointment (action) | Yes |
| POST | `/api/appointments/{id}/reschedule/` | Reschedule appointment | Yes |
| POST | `/api/appointments/feedback/` | Submit feedback | Yes |

### Pharmacy Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/pharmacy/medications/` | List medications | Yes |
| POST | `/api/pharmacy/medications/` | Create medication | Yes |
| GET | `/api/pharmacy/medications/{id}/` | Get medication details | Yes |
| PUT | `/api/pharmacy/medications/{id}/` | Update medication | Yes |
| GET | `/api/pharmacy/medications/low-stock/` | Get low stock medications | Yes |
| GET | `/api/pharmacy/prescriptions/` | List prescriptions | Yes |
| POST | `/api/pharmacy/prescriptions/` | Create prescription | Yes |
| GET | `/api/pharmacy/prescriptions/{id}/` | Get prescription details | Yes |
| POST | `/api/pharmacy/prescriptions/{id}/dispense/` | Dispense prescription | Yes |
| GET | `/api/pharmacy/transactions/` | List inventory transactions | Yes |

### Laboratory Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/laboratory/tests/` | List lab tests | Yes |
| POST | `/api/laboratory/tests/` | Create lab test | Yes |
| GET | `/api/laboratory/tests/{id}/` | Get lab test details | Yes |
| GET | `/api/laboratory/requests/` | List lab requests | Yes |
| POST | `/api/laboratory/requests/` | Create lab request | Yes |
| GET | `/api/laboratory/requests/{id}/` | Get lab request details | Yes |
| POST | `/api/laboratory/requests/{id}/collect-sample/` | Mark sample collected | Yes |
| POST | `/api/laboratory/results/` | Create lab result | Yes |
| PUT | `/api/laboratory/results/{id}/` | Update lab result | Yes |
| POST | `/api/laboratory/results/{id}/verify/` | Verify lab result | Yes |

### Billing Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/billing/invoices/` | List invoices | Yes |
| POST | `/api/billing/invoices/` | Create invoice | Yes |
| GET | `/api/billing/invoices/{id}/` | Get invoice details | Yes |
| PUT | `/api/billing/invoices/{id}/` | Update invoice | Yes |
| POST | `/api/billing/invoices/{id}/pay/` | Process payment | Yes |
| GET | `/api/billing/payments/` | List payments | Yes |
| POST | `/api/billing/payments/` | Create payment | Yes |
| GET | `/api/billing/payments/{id}/` | Get payment details | Yes |
| GET | `/api/billing/insurance-claims/` | List insurance claims | Yes |
| POST | `/api/billing/insurance-claims/` | Create insurance claim | Yes |
| GET | `/api/billing/insurance-claims/{id}/` | Get claim details | Yes |

### Analytics Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/analytics/reports/` | List reports | Yes |
| POST | `/api/analytics/reports/` | Generate report | Yes |
| GET | `/api/analytics/reports/{id}/` | Get report details | Yes |
| GET | `/api/analytics/dashboard-widgets/` | Get dashboard widgets | Yes |
| GET | `/api/analytics/metrics/` | List metrics | Yes |
| POST | `/api/analytics/metrics/` | Create metric | Yes |
| GET | `/api/analytics/statistics/dashboard/` | Dashboard statistics | Yes |
| GET | `/api/analytics/analytics/appointments/` | Appointment analytics | Yes |
| GET | `/api/analytics/analytics/revenue/` | Revenue analytics | Yes |

### AI Services Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/ai/logs/` | List AI service logs | Yes |
| GET | `/api/ai/knowledge-base/` | List knowledge base entries | Yes |
| POST | `/api/ai/knowledge-base/` | Create knowledge base entry | Yes |
| GET | `/api/ai/knowledge-base/{id}/` | Get knowledge base entry | Yes |
| POST | `/api/ai/diagnosis/` | AI diagnosis assistance | Yes |
| POST | `/api/ai/treatment/` | AI treatment recommendations | Yes |
| POST | `/api/ai/risk-assessment/` | AI risk assessment | Yes |

### Notification Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/notifications/` | List notifications | Yes |
| GET | `/api/notifications/{id}/` | Get notification details | Yes |
| POST | `/api/notifications/{id}/read/` | Mark as read | Yes |
| POST | `/api/notifications/mark-all-read/` | Mark all as read | Yes |
| GET | `/api/notifications/unread-count/` | Get unread count | Yes |
| GET | `/api/notifications/templates/` | List notification templates | Yes |
| POST | `/api/notifications/templates/` | Create notification template | Yes |
| GET | `/api/notifications/logs/` | List notification logs | Yes |
| GET | `/api/notifications/preferences/` | Get notification preferences | Yes |
| PUT | `/api/notifications/preferences/` | Update notification preferences | Yes |

## Request/Response Formats

### Request Format

#### JSON Request Body
```json
{
  "field1": "value1",
  "field2": "value2",
  "nested": {
    "field3": "value3"
  }
}
```

#### Query Parameters
- Pagination: `?page=1&page_size=20`
- Filtering: `?status=active&role=doctor`
- Searching: `?search=john`
- Ordering: `?ordering=-created_at`
- Date Range: `?date_from=2024-01-01&date_to=2024-12-31`

### Response Format

#### Success Response
```json
{
  "id": 1,
  "field1": "value1",
  "field2": "value2",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### List Response (Paginated)
```json
{
  "count": 100,
  "next": "http://api.example.com/api/patients/?page=2",
  "previous": null,
  "page_size": 20,
  "results": [
    {
      "id": 1,
      "field1": "value1"
    }
  ]
}
```

#### Error Response
```json
{
  "error": {
    "type": "ValidationError",
    "message": "Validation failed",
    "status_code": 400,
    "details": {
      "email": ["This field is required."]
    }
  }
}
```

#### Action Response
```json
{
  "message": "Action completed successfully",
  "data": {
    "id": 1,
    "status": "completed"
  }
}
```

## HTTP Status Codes

| Code | Description | Usage |
|------|-------------|-------|
| 200 | OK | Successful GET, PUT, PATCH |
| 201 | Created | Successful POST |
| 204 | No Content | Successful DELETE |
| 400 | Bad Request | Validation errors |
| 401 | Unauthorized | Authentication required |
| 403 | Forbidden | Permission denied |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Resource conflict |
| 422 | Unprocessable Entity | Semantic errors |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |

## Filtering, Sorting, and Pagination

### Filtering
- Use query parameters for filtering
- Multiple filters can be combined
- Example: `/api/patients/?status=active&gender=male`

### Sorting
- Use `ordering` parameter
- Prefix with `-` for descending order
- Example: `/api/patients/?ordering=-created_at`

### Pagination
- Default page size: 20
- Maximum page size: 100
- Use `page` and `page_size` parameters
- Example: `/api/patients/?page=1&page_size=50`

### Search
- Full-text search across specified fields
- Use `search` parameter
- Example: `/api/patients/?search=john`

## Rate Limiting

### Rate Limit Strategy
- Authenticated users: 1000 requests/hour
- Anonymous users: 100 requests/hour
- Burst limit: 10 requests/second

### Rate Limit Headers
```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1609459200
```

### Rate Limit Exceeded Response
```json
{
  "error": {
    "type": "RateLimitExceeded",
    "message": "Rate limit exceeded. Please try again later.",
    "status_code": 429
  }
}
```

## API Documentation

### OpenAPI/Swagger
- Automatic API documentation with drf-spectacular
- Available at: `/api/docs/` (Swagger UI)
- Available at: `/api/redoc/` (ReDoc)
- Schema available at: `/api/schema/`

### Documentation Features
- Interactive API testing
- Request/response examples
- Authentication integration
- Model schemas

## Error Handling

### Error Response Structure
All errors follow a consistent structure:
```json
{
  "error": {
    "type": "ErrorType",
    "message": "Human-readable message",
    "status_code": 400,
    "details": {}
  }
}
```

### Common Error Types
- `ValidationError`: Input validation failed
- `AuthenticationError`: Authentication failed
- `PermissionDenied`: Insufficient permissions
- `NotFound`: Resource not found
- `RateLimitExceeded`: Rate limit exceeded
- `InternalServerError`: Server error

## Best Practices

### For API Consumers
1. **Always validate input** before sending requests
2. **Handle errors gracefully** with appropriate fallbacks
3. **Use pagination** for large datasets
4. **Cache responses** where appropriate
5. **Implement exponential backoff** for retries
6. **Use appropriate HTTP methods** (GET for read, POST for create, etc.)
7. **Include authentication headers** for protected endpoints
8. **Handle rate limits** by respecting headers
9. **Use API versioning** to avoid breaking changes
10. **Monitor API status** for availability

### For API Developers
1. **Keep endpoints RESTful** and resource-based
2. **Use consistent naming** conventions
3. **Provide clear error messages** with actionable information
4. **Implement proper pagination** for list endpoints
5. **Use appropriate HTTP status codes**
6. **Validate all inputs** on server side
7. **Document all endpoints** thoroughly
8. **Version APIs** to maintain backward compatibility
9. **Implement rate limiting** to prevent abuse
10. **Log API requests** for monitoring and debugging

## Security Best Practices

### Authentication
- Always use HTTPS in production
- Never expose tokens in URLs
- Implement token rotation
- Use short-lived access tokens
- Blacklist revoked tokens

### Authorization
- Implement role-based access control
- Validate permissions on every request
- Use least privilege principle
- Log authorization failures

### Data Protection
- Sanitize all inputs
- Validate data types and ranges
- Implement rate limiting
- Use parameterized queries (ORM handles this)
- Never expose sensitive data in responses

## API Versioning Strategy

### Versioning Approach
- URL-based versioning: `/api/v1/`, `/api/v2/`
- Maintain backward compatibility for at least 2 major versions
- Communicate deprecation via headers

### Deprecation Process
1. Add deprecation header to old version
2. Document migration guide
3. Maintain old version for 6 months
4. Remove old version after deprecation period

### Version Headers
```
API-Version: v1
Deprecation: true
Sunset: 2024-12-31
Link: <https://api.example.com/api/v2/>; rel="successor-version"
```

## Webhooks (Future)

### Webhook Configuration
- Configure webhook URLs in admin panel
- Select events to subscribe to
- Configure authentication (HMAC signature)

### Supported Events
- `patient.created`
- `patient.updated`
- `appointment.created`
- `appointment.completed`
- `prescription.dispensed`
- `lab_result.verified`
- `invoice.paid`

### Webhook Payload
```json
{
  "event": "patient.created",
  "timestamp": "2024-01-01T00:00:00Z",
  "data": {
    "id": 1,
    "patient_id": "PTN123456",
    ...
  },
  "signature": "hmac_signature"
}
```

## SDKs (Future)

### Planned SDKs
- JavaScript/TypeScript
- Python
- Java
- PHP

### SDK Features
- Authentication handling
- Request/response serialization
- Error handling
- Retry logic
- Type definitions

## Monitoring and Analytics

### API Metrics
- Request count per endpoint
- Response times
- Error rates
- Rate limit violations
- Authentication failures

### Logging
- Log all requests with timing
- Log errors with stack traces
- Log authentication events
- Log rate limit violations

### Alerts
- High error rate (>5%)
- Slow response times (>2s)
- Rate limit violations spike
- Authentication failures spike
