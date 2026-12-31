"""Email/password and Google customer authentication."""
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
import smtplib
import ssl

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError, VerifyMismatchError
from fastapi import APIRouter, Depends, Header, HTTPException, status
from google.auth.transport import requests as google_requests
from google.oauth2 import id_token as google_id_token
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth_schemas import (
    EmailRequest, GoogleLoginRequest, LoginRequest, RegisterRequest,
    ResetPasswordRequest, TokenResponse, UserRead,
)
from app.config import (
    AUTH_SECRET_KEY, AUTH_TOKEN_ISSUER, GOOGLE_CLIENT_ID, PUBLIC_API_URL,
    SMTP_FROM, SMTP_HOST, SMTP_PASSWORD, SMTP_PORT, SMTP_USE_SSL, SMTP_USERNAME,
)
from app.database import get_db
from app.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])
password_hasher = PasswordHasher()


def _require_auth_config() -> None:
    if not AUTH_SECRET_KEY:
        raise HTTPException(status_code=503, detail="Authentication is not configured by the operator.")


def _make_token(user: User, purpose: str, expires_minutes: int) -> str:
    _require_auth_config()
    now = datetime.now(timezone.utc)
    return jwt.encode(
        {"sub": user.id, "email": user.email, "purpose": purpose, "iss": AUTH_TOKEN_ISSUER,
         "iat": now, "exp": now + timedelta(minutes=expires_minutes)},
        AUTH_SECRET_KEY, algorithm="HS256",
    )


def _read_token(token: str, purpose: str) -> dict:
    _require_auth_config()
    try:
        payload = jwt.decode(token, AUTH_SECRET_KEY, algorithms=["HS256"], issuer=AUTH_TOKEN_ISSUER)
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=400, detail="Invalid or expired token.") from exc
    if payload.get("purpose") != purpose:
        raise HTTPException(status_code=400, detail="Invalid token purpose.")
    return payload


def _send_email(recipient: str, subject: str, body: str) -> None:
    if not all((SMTP_HOST, SMTP_FROM, SMTP_USERNAME, SMTP_PASSWORD)):
        raise HTTPException(status_code=503, detail="Email delivery is not configured by the operator.")
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = SMTP_FROM
    message["To"] = recipient
    message.set_content(body)
    try:
        if SMTP_USE_SSL:
            with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, context=ssl.create_default_context(), timeout=15) as server:
                server.login(SMTP_USERNAME, SMTP_PASSWORD)
                server.send_message(message)
        else:
            with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
                server.starttls(context=ssl.create_default_context())
                server.login(SMTP_USERNAME, SMTP_PASSWORD)
                server.send_message(message)
    except (OSError, smtplib.SMTPException) as exc:
        raise HTTPException(status_code=503, detail="Email delivery is temporarily unavailable.") from exc


def _user_read(user: User) -> UserRead:
    return UserRead(id=user.id, email=user.email, full_name=user.full_name, is_verified=user.is_verified)


def _access_response(user: User) -> TokenResponse:
    token = _make_token(user, "access", 60)
    return TokenResponse(access_token=token, user=_user_read(user))


def current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Bearer access token required.")
    payload = _read_token(authorization[7:], "access")
    user = db.get(User, payload.get("sub"))
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="Account is unavailable.")
    return user


@router.post("/register", response_model=UserRead, status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)) -> UserRead:
    _require_auth_config()
    if not PUBLIC_API_URL or not all((SMTP_HOST, SMTP_FROM, SMTP_USERNAME, SMTP_PASSWORD)):
        raise HTTPException(status_code=503, detail="Account email verification is not configured by the operator.")
    email = str(payload.email).lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(email=email, full_name=payload.full_name.strip(),
                password_hash=password_hasher.hash(payload.password), is_verified=False)
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with this email already exists.") from exc
    db.refresh(user)
    token = _make_token(user, "verify_email", 30)
    verify_url = f"{PUBLIC_API_URL.rstrip('/')}/api/v1/auth/verify-email?token={token}" if PUBLIC_API_URL else ""
    if not verify_url:
        raise HTTPException(status_code=503, detail="Account created, but verification email URL is not configured.")
    _send_email(user.email, "Verify your OrbitalDB account",
                f"Welcome to OrbitalDB. Verify your email using this link (valid for 30 minutes):\n{verify_url}")
    return _user_read(user)


@router.get("/verify-email", response_model=UserRead)
def verify_email(token: str, db: Session = Depends(get_db)) -> UserRead:
    payload = _read_token(token, "verify_email")
    user = db.get(User, payload.get("sub"))
    if user is None:
        raise HTTPException(status_code=404, detail="Account not found.")
    user.is_verified = True
    db.commit()
    db.refresh(user)
    return _user_read(user)


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    if user is None or not user.password_hash:
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    try:
        password_hasher.verify(user.password_hash, payload.password)
    except (VerificationError, VerifyMismatchError) as exc:
        raise HTTPException(status_code=401, detail="Email or password is incorrect.") from exc
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled.")
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Verify your email before signing in.")
    if password_hasher.check_needs_rehash(user.password_hash):
        user.password_hash = password_hasher.hash(payload.password)
        db.commit()
    return _access_response(user)


@router.post("/forgot-password")
def forgot_password(payload: EmailRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    user = db.scalar(select(User).where(User.email == str(payload.email).lower()))
    # Always return the same response to avoid exposing whether an email is registered.
    if user and user.is_active and user.password_hash and PUBLIC_API_URL:
        token = _make_token(user, "reset_password", 15)
        reset_url = f"{PUBLIC_API_URL.rstrip('/')}/reset-password?token={token}"
        _send_email(user.email, "Reset your OrbitalDB password",
                    f"Use this link to reset your password (valid for 15 minutes):\n{reset_url}")
    return {"message": "If the account exists, password reset instructions will be sent."}


@router.post("/reset-password")
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)) -> dict[str, str]:
    token_data = _read_token(payload.token, "reset_password")
    user = db.get(User, token_data.get("sub"))
    if user is None or not user.is_active or not user.password_hash:
        raise HTTPException(status_code=400, detail="Password reset link is invalid.")
    user.password_hash = password_hasher.hash(payload.new_password)
    db.commit()
    return {"message": "Password updated successfully."}


@router.post("/google", response_model=TokenResponse)
def google_login(payload: GoogleLoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    if not GOOGLE_CLIENT_ID:
        raise HTTPException(status_code=503, detail="Google sign-in is not configured by the operator.")
    try:
        claims = google_id_token.verify_oauth2_token(
            payload.id_token, google_requests.Request(), GOOGLE_CLIENT_ID
        )
    except ValueError as exc:
        raise HTTPException(status_code=401, detail="Google identity token is invalid.") from exc
    email = str(claims.get("email", "")).lower()
    subject = claims.get("sub")
    if not email or not subject or not claims.get("email_verified"):
        raise HTTPException(status_code=401, detail="Google account email is not verified.")
    user = db.scalar(select(User).where(User.email == email))
    if user is None:
        user = User(email=email, full_name=str(claims.get("name", ""))[:120],
                    google_subject=subject, is_verified=True)
        db.add(user)
    elif user.google_subject not in (None, subject):
        raise HTTPException(status_code=409, detail="This email is linked to another Google identity.")
    else:
        user.google_subject = subject
        user.is_verified = True
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled.")
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Google account could not be linked.") from exc
    db.refresh(user)
    return _access_response(user)


@router.get("/me", response_model=UserRead)
def me(user: User = Depends(current_user)) -> UserRead:
    return _user_read(user)
