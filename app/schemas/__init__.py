from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List, Any
from app.models import UserRole

# ── Generic Response ──────────────────────────────────────────────────────────
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None

class PaginatedResponse(BaseModel):
    success: bool = True
    message: str = "OK"
    data: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int

# ── Auth ──────────────────────────────────────────────────────────────────────
class UserRegister(BaseModel):
    full_name: str
    email: EmailStr
    password: str
    role: UserRole = UserRole.patient

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    user_id: int

class ForgotPasswordRequest(BaseModel):
    email: EmailStr

class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

    @field_validator("new_password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v

# ── User ──────────────────────────────────────────────────────────────────────
class UserOut(BaseModel):
    id: int
    full_name: str
    email: str
    role: UserRole
    is_active: bool
    created_at: Optional[datetime]

    model_config = {"from_attributes": True}

# ── Doctor Profile ────────────────────────────────────────────────────────────
class DoctorProfileCreate(BaseModel):
    name: str
    specialization: str

class DoctorProfileUpdate(DoctorProfileCreate):
    specialization: Optional[str] = None

    model_config = {"from_attributes": True}

# ── Appointment ───────────────────────────────────────────────────────────────
class AppointmentCreate(BaseModel):
    doctor_id: int
    appointment_date: str   # YYYY-MM-DD
    appointment_time: str   # HH:MM
    reason: Optional[str] = None

    @field_validator("appointment_date")
    @classmethod
    def validate_date(cls, v):
        from datetime import date
        try:
            datetime.strptime(v, "%Y-%m-%d")
        except ValueError:
            raise ValueError("Date must be YYYY-MM-DD")
        return v

class AppointmentStatusUpdate(BaseModel):
    status: str

class AppointmentOut(BaseModel):
    id: int
    doctor_id: int
    appointment_date: str
    appointment_time: str
    reason: Optional[str] = None
    status: str

    model_config = {
        "from_attributes": True
    }









