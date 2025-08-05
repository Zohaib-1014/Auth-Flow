# crud/crud.py
from sqlalchemy.orm import Session
from models.models import User, RoleEnum
from schemas.schemas import UserCreate
from passlib.context import CryptContext
from typing import Optional

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()

def get_users(db: Session):
    return db.query(User).all()


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()

def create_user(db: Session, user: UserCreate) -> User:
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        role="user",  # ✅ Default role
)

    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user



def block_user(db: Session, email: str):
    user = get_user_by_email(db, email)
    if user:
        user.is_blocked = True
        db.commit()
        return True
    return False

def unblock_user(db: Session, email: str):
    user = get_user_by_email(db, email)
    if user:
        user.is_blocked = False
        db.commit()
        return True
    return False

def update_password(db: Session, email: str, new_password: str):
    user = get_user_by_email(db, email)
    if user:
        user.hashed_password = get_password_hash(new_password)
        db.commit()
        return True
    return False
