from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.schemas.user import UserRegister, UserLogin, UserResponse, TokenResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Register a new user.
    - Validates email, username, and password
    - Hashes password using bcrypt
    - Prevents duplicate registrations
    """
    return AuthService.register_user(db=db, user_in=user_data)


@router.post("/login", response_model=TokenResponse)
def login(login_data: UserLogin, db: Session = Depends(get_db)):
    """
    Authenticate user credentials.
    - Validates email and password
    - Returns JWT access token
    """
    return AuthService.authenticate_user(db=db, login_data=login_data)
