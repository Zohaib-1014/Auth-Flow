
from jose import jwt, JWTError
from fastapi import HTTPException
from sqlalchemy.orm import Session
from crud.crud import get_user_by_email
from config import SECRET_KEY, ALGORITHM
from models.models import User

def get_user_from_token(db: Session, token: str) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        user = get_user_by_email(db, email)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
