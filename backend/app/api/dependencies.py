
import uuid

from fastapi import Header
from app.models.membership import Membership
from app.models.organization import Organization
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from app.models.membership import MembershipRole
from app.core.tokens import decode_access_token
from app.db.session import get_db
from app.models.user import User


oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Authenticate a request using its JWT bearer token.

    The token identifies the user; the database confirms
    that the user still exists and is active.
    """

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        user_id = uuid.UUID(payload["sub"])

    except (InvalidTokenError, ValueError, KeyError):
        raise credentials_exception

    user = (
        db.query(User)
        .filter(User.id == user_id)
        .first()
    )

    if user is None or not user.is_active:
        raise credentials_exception

    return user


def get_current_membership(
    organization_id: uuid.UUID = Header(alias="X-Organization-ID"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Membership:

    membership = (
        db.query(Membership)
        .join(
            Organization,
            Organization.id == Membership.organization_id,
        )
        .filter(
            Membership.user_id == current_user.id,
            Membership.organization_id == organization_id,
            Organization.is_active.is_(True),
        )
        .first()
    )

    if membership is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have access to this organization.",
        )

    return membership


def require_membership_roles(*allowed_roles: MembershipRole):
    def role_checker(
        membership: Membership = Depends(get_current_membership),
    ) -> Membership:

        if membership.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action.",
            )

        return membership

    return role_checker