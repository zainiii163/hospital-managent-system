# Refactoring Guide

This document describes the layered architecture, recent refactors, and recommended improvements for the Hospital Management System.

## Architecture layers

```
HTTP (views / ViewSets)
        ↓
Services (business rules, transactions)
        ↓
Repositories (queries, search, pagination)  [optional per app]
        ↓
Django ORM (models)
```

| Layer | Location | Responsibility |
|-------|----------|----------------|
| **Views** | `apps/<app>/views.py` | HTTP, permissions, serialization |
| **Services** | `apps/<app>/services.py`, `services/base.py` | Validation, workflows, side effects |
| **Repositories** | `repositories/base.py`, app repositories | Reusable queries |
| **Models** | `apps/<app>/models.py` | Schema and model methods |

## Recent refactors (patients module)

### 1. `BaseService` ↔ `BaseRepository` alignment

**Problem:** `PatientService` and related services called `get_all(filters=..., order_by=...)`, but `BaseService.get_all` only accepted flat `**kwargs`, so filters were ignored at runtime.

**Fix:** `services/base.py` now delegates `get_by_id` and `get_all` to `self.repository` when a repository is attached. The same keyword API works with or without a repository.

### 2. DRY patient timeline events

**Problem:** Six methods duplicated `PatientTimeline.objects.create(...)` with nearly identical fields.

**Fix:** Shared helper `create_patient_timeline_event()` in `apps/patients/services.py`. All clinical write operations use it inside `transaction.atomic()` blocks.

### 3. Consistent patient lookup

**Problem:** Some methods used `Patient.objects.get(id=...)` (unhandled `DoesNotExist`), others used `get_by_id` + manual checks.

**Fix:** `get_patient_or_raise(patient_id)` raises `ValidationError("Patient not found.")` for a single, API-friendly error shape.

### 4. Explicit `__init__` on leaf services removed

Services that only called `super().__init__(Model)` no longer need empty constructors; Django model class is passed implicitly via `BaseService[Model]` usage pattern in each service class body.

## Code patterns to follow

### Service method template

```python
def create_something(self, patient: Patient, actor, **kwargs):
    with transaction.atomic():
        record = self.create(patient=patient, created_by=actor, **kwargs)
        create_patient_timeline_event(
            patient,
            'event_type_key',
            'Human-readable title',
            performed_by=actor,
            related_record_id=record.id,
            related_record_type='ModelName',
        )
        return record
```

### When to add a repository

Add a `*Repository` subclass when you have:

- Multi-field search
- Repeated `select_related` / `prefetch_related` sets
- Complex filters used in more than one service or view

Keep simple one-off queries in the service via `get_all(filters={...})`.

### Prefer ViewSets + queryset filters for list APIs

Patient list endpoints use `filter_patients_queryset()` in views and DRF permissions—not the service layer. Services are for **commands** (register, upload report) and **aggregations** (statistics, timeline).

## Recommended next refactors

Priority order for other apps:

| Area | Issue | Suggested action |
|------|--------|------------------|
| `apps/doctors/services.py` | Static methods, no `BaseService` | Introduce `DoctorRepository`; move dashboard queries behind service methods |
| `apps/appointments/services.py` | Mixed view + service logic | Extract booking rules; share slot validation with `ai_scheduling.py` |
| `apps/pharmacy/services/` | Multiple small service files | Good split—add shared `StockTransactionMixin` if duplicate inventory math appears |
| `apps/authentication/` | `middleware.py` + `role_middleware.py` | Document which middleware runs first; merge if duplicate path checks |
| Views | Fat `register` action in `PatientViewSet` | Move user creation to `AuthenticationService` + thin view |
| Tests | Sparse service tests | Add `tests/test_patient_services.py` for ID generation and timeline side effects |

## Anti-patterns to avoid

1. **Calling ORM directly in views** for multi-step workflows—use a service.
2. **Duplicating RBAC** in views when `queryset_filters.py` already scopes data.
3. **Returning mock AI data** when `OPENAI_API_KEY` is set—always log via `AIServiceLog`.
4. **Mixing repository and service `get_all` signatures**—use `filters=` / `order_by=` only (now supported on `BaseService`).

## Running checks after refactors

```bash
python manage.py check
python manage.py test apps.patients
```

## Related documentation

- [Developer Guide](DEVELOPER_GUIDE.md) — day-to-day workflow
- [Architecture](ARCHITECTURE.md) — system design
- [API Strategy](API_STRATEGY.md) — REST conventions
