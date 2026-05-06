# Hospital Management API — Advanced Backend
A production-grade FastAPI application implementing advanced backend features including JWT authentication, RBAC, appointment management, file handling, caching, and more.
## 📁 Project Structure
```
hospital_api/
├── app/
│   ├── main.py                  # FastAPI app + global exception handlers
│   ├── config.py                # Pydantic settings (reads .env)
│   ├── database.py              # SQLAlchemy engine + session + get_db
│   ├── models/
│   │   └── __init__.py          # User, DoctorProfile, Appointment, FileMetadata
│   ├── schemas/
│   │   └── __init__.py          # Pydantic request/response schemas
│   ├── services/
│   │   ├── auth_service.py      # Register, login, forgot/reset password
│   │   ├── doctor_service.py    # Doctor CRUD + search/filter + cache
│   │   ├── appointment_service.py # Booking, status updates, filters
│   │   └── file_service.py      # Upload, validate, store metadata
│   ├── routers/
│   │   ├── auth.py              # /api/auth/*
│   │   ├── doctors.py           # /api/doctors/*
│   │   ├── appointments.py      # /api/appointments/*
│   │   ├── files.py             # /api/files/*
│   │   └── admin.py             # /api/admin/*
│   ├── utils/
│   │   ├── auth.py              # JWT helpers, get_current_user, require_roles
│   │   ├── response.py          # Standardized success/error/paginate helpers
│   │   ├── file_handler.py      # File type + size validation
│   │   └── cache.py             # Simple in-memory TTL cache
│   └── tests/
│       └── test_api.py          # pytest unit tests (25+ test cases)

# Architecture Overview
- **Routers**: HTTP layer only — route params, auth injection, call service
- **Services**: All business logic (validation, transactions, cache)
- **Models**: SQLAlchemy ORM models  
- **Schemas**: Pydantic v2 models for request validation & response serialization
- **Utils**: Stateless helpers (JWT, hashing, file validation, cache, response builders)

# API Reference
# Authentication

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/register` | — | Register (patient/doctor/admin) |
| POST | `/api/auth/login` | — | Login → JWT token |
| POST | `/api/auth/forgot-password` | — | Generate reset token |
| POST | `/api/auth/reset-password` | — | Reset password via token |

# Doctors
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/doctors/profile` | Doctor | Create profile |
| PUT | `/api/doctors/profile` | Doctor | Update profile |
| GET | `/api/doctors/` | Public | List/search doctors |
| GET | `/api/doctors/{id}` | Public | Get doctor by ID |

# Appointments
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/appointments/` | Any | Book appointment |
| GET | `/api/appointments/` | Any | List (scoped by role) |
| GET | `/api/appointments/{id}` | Any | Get by ID |
| PATCH | `/api/appointments/{id}/status` | Doctor/Admin | Update status |

# Files
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/files/upload` | Any | Upload file |
| GET | `/api/files/` | Any | List my files |

#Admin
| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/admin/users` | Admin | List all users |
| PATCH | `/api/admin/users/{id}/deactivate` | Admin | Deactivate user |
| PATCH | `/api/admin/users/{id}/activate` | Admin | Activate user |

