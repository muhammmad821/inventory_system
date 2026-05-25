from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.models.user import User
from app.schemas.auth import SignupSchema, LoginSchema
from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token
)

from jose import jwt
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

# Router
router = APIRouter(
    prefix="/auth",
    tags=["Auth"]
)


# =====================================================
# SIGNUP
# =====================================================
@router.post("/signup")
def signup(
    user: SignupSchema,
    db: Session = Depends(get_db)
):

    # Check if email already exists
    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already exists"
        )

    # Hash password
    hashed_password = hash_password(user.password)

    # Create new user
    new_user = User(
        full_name=user.full_name,
        email=user.email,
        password=hashed_password,
        role=user.role
    )

    # Save user
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {
        "message": "User created successfully"
    }


# =====================================================
# LOGIN
# =====================================================
@router.post("/login")
def login(
    user: LoginSchema,
    db: Session = Depends(get_db)
):

    # Find user
    db_user = db.query(User).filter(
        User.email == user.email
    ).first()

    # Check if user exists
    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Verify password
    if not verify_password(
        user.password,
        db_user.password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid password"
        )

    # Create access token
    access_token = create_access_token(
        data={
            "sub": db_user.email,
            "role": db_user.role
        }
    )

    # Create refresh token
    refresh_token = create_refresh_token(
        data={
            "sub": db_user.email,
            "role": db_user.role
        }
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# REFRESH TOKEN

@router.post("/refresh")
def refresh_token(token: str):

    try:

        # Decode refresh token
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        # Verify token type
        if payload.get("type") != "refresh":
            raise HTTPException(
                status_code=401,
                detail="Invalid refresh token"
            )

        # Create new access token
        new_access_token = create_access_token(
            data={
                "sub": payload["sub"],
                "role": payload["role"]
            }
        )

        return {
            "access_token": new_access_token,
            "token_type": "bearer"
        }

    except:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )