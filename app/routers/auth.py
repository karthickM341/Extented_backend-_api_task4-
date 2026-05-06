from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import UserRegister, UserLogin, ForgotPasswordRequest, ResetPasswordRequest
from app.services.auth_service import AuthService
from app.utils.response import success_response
import logging

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
logger = logging.getLogger(__name__)


def send_reset_email_task(email: str, token: str):
    """Background task simulating email send."""
    logger.info(f"[BG TASK] Sending password reset email to {email}. Token: {token}")


@router.post("/register", summary="Register a new user")
def register(data: UserRegister, db: Session = Depends(get_db)):
    user = AuthService.register(db, data)
    return success_response(
        {"id": user.id, "email": user.email, "role": user.role.value},
        "User registered successfully"
    )


@router.post("/login", summary="Login and receive JWT")
def login(data: UserLogin, db: Session = Depends(get_db)):
    token_data = AuthService.login(db, data)
    return success_response(token_data, "Login successful")


@router.post("/forgot-password", summary="Request password reset token")
def forgot_password(
    data: ForgotPasswordRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    token = AuthService.forgot_password(db, data.email)
    background_tasks.add_task(send_reset_email_task, data.email, token)
    return success_response(
        {"reset_token": token},  # Exposed for demo only; in prod only email link
        "Password reset token generated. Check your email."
    )


@router.post("/reset-password", summary="Reset password using token")
def reset_password(data: ResetPasswordRequest, db: Session = Depends(get_db)):
    AuthService.reset_password(db, data.token, data.new_password)
    return success_response(message="Password reset successfully")
