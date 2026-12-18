from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.schemas.auth import AuthResponse, RegisterRequest, UserProfile
from app.api.dependencies import get_current_user
from app.core.tokens import create_access_token
from app.db.session import get_db
from app.models.membership import Membership
from app.models.organization import Organization
from app.schemas.auth import AuthResponse, RegisterRequest
from app.services.auth_service import create_account, authenticate_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
):
    try:
        user, organization = create_account(db, payload)

    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered.",
        )

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Account could not be created with these details.",
        )

    access_token = create_access_token(str(user.id))

    return AuthResponse(
        access_token=access_token,
        user=user,
        organization_id=organization.id,
    )


@router.post(
    "/login",
    response_model=AuthResponse,
)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    user = authenticate_user(
        db=db,
        email=form_data.username,
        password=form_data.password,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    membership = (
        db.query(Membership)
        .filter(Membership.user_id == user.id)
        .first()
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not associated with an organization.",
        )

    organization = (
        db.query(Organization)
        .filter(
            Organization.id == membership.organization_id,
            Organization.is_active.is_(True),
        )
        .first()
    )

    if organization is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Organization is inactive or unavailable.",
        )

    access_token = create_access_token(str(user.id))

    return AuthResponse(
        access_token=access_token,
        user=user,
        organization_id=organization.id,
    )

@router.get("/me", response_model=UserProfile)
def get_me(
    current_user=Depends(get_current_user),
):
    return current_user