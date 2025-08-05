from sqlalchemy.orm import Session
from database.database import SessionLocal
from crud import crud
from schemas.schemas import UserCreate
from models.models import RoleEnum

def create_default_admin():
    db: Session = SessionLocal()
    admin_email = "admin@gmail.com"
    existing_admin = crud.get_user_by_email(db, admin_email)
    if not existing_admin:
        admin = UserCreate(
            email=admin_email,
            username="admin",
            password="admin123",
            role=RoleEnum.admin
        )
        user = crud.create_user(db, admin)
        user.is_verified = True
        db.commit()
        print("✅ Default admin created:", admin_email)
    else:
        print("ℹ️ Default admin already exists:", admin_email)
