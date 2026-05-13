from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend import models, schemas
from typing import List

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", response_model=schemas.User)
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    try:
        db_user = db.query(models.UserRegistration).filter(models.UserRegistration.loginid == user.loginid).first()
        if db_user:
            raise HTTPException(status_code=400, detail="Login ID already registered")
        
        new_user = models.UserRegistration(
            name=user.name,
            loginid=user.loginid,
            password=user.password, # In a real app, hash this!
            mobile=user.mobile,
            email=user.email,
            locality=user.locality,
            address=user.address,
            city=user.city,
            state=user.state,
            status="waiting"
        )
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return new_user
    except Exception as e:
        print(f"REGISTRATION ERROR: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")

@router.post("/login")
def login(request: schemas.LoginRequest, db: Session = Depends(get_db)):
    # Handle Admin Login
    if request.loginid == "admin" and request.password == "admin":
        return {"access_token": "admin_token", "token_type": "bearer", "role": "admin"}

    user = db.query(models.UserRegistration).filter(
        models.UserRegistration.loginid == request.loginid,
        models.UserRegistration.password == request.password
    ).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if user.status != "activated":
        raise HTTPException(status_code=403, detail="Account not activated")
    
    return {
        "access_token": f"user_{user.id}_token",
        "token_type": "bearer",
        "role": "user",
        "user_id": user.id,
        "name": user.name
    }
