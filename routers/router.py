from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from jose import JWTError, jwt
from database.database import get_db
from crud import crud
from schemas import schemas
from auth.auth import (
    create_access_token,
    create_refresh_token,
    decode_token,
)
from crud.crud import verify_password
import random
from utils.email_sender import send_verification_email

SECRET_KEY = "secret_key"
ALGORITHM = "HS256"

router = APIRouter()

# Temporary in-memory store
verification_codes = {}

# ---------- AUTH ROUTES ----------

@router.post("/auth/register", tags=["auth"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    created_user = crud.create_user(db, user)
    code = str(random.randint(100000, 999999))
    verification_codes[user.email] = code
    send_verification_email(user.email, code)
    return {"msg": "Verification code sent to your email"}


@router.post("/auth/confirm", tags=["auth"])
def confirm_email(data: schemas.VerifyCodeRequest, db: Session = Depends(get_db)):
    expected_code = verification_codes.get(data.email)
    if expected_code != data.code:
        raise HTTPException(status_code=400, detail="Invalid verification code")
    user = crud.get_user_by_email(db, data.email)
    if user:
        user.is_verified = True
        db.commit()
    return {"msg": "Email verified successfully"}


@router.post("/auth/login", response_model=schemas.Token, tags=["auth"])
def login(user_credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, user_credentials.email)
    if not user or not verify_password(user_credentials.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not user.is_verified:
        raise HTTPException(status_code=403, detail="Email not verified")
    if user.is_blocked:
        raise HTTPException(status_code=403, detail="User is blocked")

    access_token = create_access_token(data={"sub": user.email, "role": user.role})
    refresh_token = create_refresh_token(data={"sub": user.email, "role": user.role})
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


@router.post("/auth/refresh", response_model=schemas.Token, tags=["auth"])
def refresh_token(token: str):
    token_data = decode_token(token)
    if not token_data:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    new_access_token = create_access_token(data={"sub": token_data.email, "role": token_data.role})
    new_refresh_token = create_refresh_token(data={"sub": token_data.email, "role": token_data.role})
    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


@router.post("/auth/forget-password", tags=["auth"])
def forget_password(req: schemas.EmailRequest):
    code = str(random.randint(100000, 999999))
    verification_codes[req.email] = code
    send_verification_email(req.email, code, purpose="password reset")
    return {"msg": "Reset code sent to your email"}


@router.post("/auth/reset-password", tags=["auth"])
def reset_password(req: schemas.NewPasswordWithCode, db: Session = Depends(get_db)):
    code = verification_codes.get(req.email)
    if code != req.code:
        raise HTTPException(status_code=400, detail="Invalid reset code")
    success = crud.update_password(db, req.email, req.new_password)
    if not success:
        raise HTTPException(status_code=404, detail="User not found")
    return {"msg": "Password reset successfully"}


@router.post("/auth/change-password", tags=["auth"])
def change_password(req: schemas.ResetPasswordRequest, db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, req.email)
    if not user or not verify_password(req.old_password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect email or password")
    crud.update_password(db, req.email, req.new_password)
    return {"msg": "Password changed successfully"}


# ---------- USER ROUTE ----------

@router.post("/user/profile", tags=["user"])
def user_profile(req: schemas.ProfileRequest, db: Session = Depends(get_db)):
    try:
        payload = jwt.decode(req.access_token, SECRET_KEY, algorithms=[ALGORITHM])
        token_email = payload.get("sub")
        if token_email != req.email:
            raise HTTPException(status_code=403, detail="Access token does not match the provided email")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired access token")

    user = crud.get_user_by_email(db, req.email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role
    }


# ---------- ADMIN ROUTES ----------

@router.get("/admin/users", tags=["admin"])
def get_all_users(access_token: str, db: Session = Depends(get_db)):
    token_data = decode_token(access_token)
    if not token_data or token_data.role != "admin":
        raise HTTPException(status_code=403, detail="Access forbidden: Admins only")
    return crud.get_users(db)


@router.post("/admin/block-user", tags=["admin"])
def block_user(req: schemas.AdminEmailRequest, db: Session = Depends(get_db)):
    token_data = decode_token(req.access_token)
    if not token_data or token_data.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can perform this action")

    user = crud.get_user_by_email(db, req.email)
    if not user:
        raise HTTPException(status_code=404, detail="User to block not found")

    user.is_blocked = True
    db.commit()
    return {"message": f"User {user.email} has been blocked"}


@router.post("/admin/unblock-user", tags=["admin"])
def unblock_user(req: schemas.AdminEmailRequest, db: Session = Depends(get_db)):
    token_data = decode_token(req.access_token)
    if not token_data or token_data.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can perform this action")

    user = crud.get_user_by_email(db, req.email)
    if not user:
        raise HTTPException(status_code=404, detail="User to unblock not found")

    user.is_blocked = False
    db.commit()
    return {"message": f"User {user.email} has been unblocked"}


@router.post("/admin/make-admin", tags=["admin"])
def make_admin(req: schemas.AdminEmailRequest, db: Session = Depends(get_db)):
    token_data = decode_token(req.access_token)
    if not token_data or token_data.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can perform this action")

    user = crud.get_user_by_email(db, req.email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.role = "admin"
    db.commit()
    return {"message": f"User {user.email} promoted to admin"}


@router.post("/admin/remove-admin", tags=["admin"])
def remove_admin(req: schemas.AdminEmailRequest, db: Session = Depends(get_db)):
    token_data = decode_token(req.access_token)
    if not token_data or token_data.role != "admin":
        raise HTTPException(status_code=403, detail="Only admin can perform this action")

    user = crud.get_user_by_email(db, req.email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.role = "user"
    db.commit()
    return {"message": f"User {user.email} demoted to user"}


@router.get("/fix-admin-role")
def fix_admin_role(db: Session = Depends(get_db)):
    admin = crud.get_user_by_email(db, "admin@gmail.com")
    if not admin:
        raise HTTPException(status_code=404, detail="Admin user not found")
    admin.role = "admin"
    db.commit()
    return {"msg": "Admin role updated successfully"}
