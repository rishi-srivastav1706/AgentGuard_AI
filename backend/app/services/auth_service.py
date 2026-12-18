import re
import uuid

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.membership import Membership, MembershipRole
from app.models.organization import Organization
from app.models.user import User
from app.schemas.auth import RegisterRequest


def create_account(
    db: Session,
    payload: RegisterRequest,
) -> tuple[User, Organization]:

    normalized_email = str(payload.email).strip().lower()

    existing_user = (
        db.query(User)
        .filter(func.lower(User.email) == normalized_email)
        .first()
    )

    if existing_user:
        raise ValueError("Email already registered.")

    slug_base = re.sub(
        r"[^a-z0-9]+",
        "-",
        payload.organization_name.lower(),
    ).strip("-")

    if not slug_base:
        slug_base = "workspace"

    organization_slug = f"{slug_base}-{uuid.uuid4().hex[:8]}"

    user = User(
        email=normalized_email,
        password_hash=hash_password(payload.password),
        full_name=payload.full_name.strip(),
    )

    try:
        db.add(user)
        db.flush()

        organization = Organization(
            name=payload.organization_name.strip(),
            slug=organization_slug,
        )

        db.add(organization)
        db.flush()

        membership = Membership(
            organization_id=organization.id,
            user_id=user.id,
            role=MembershipRole.OWNER,
        )

        db.add(membership)
        db.commit()

        db.refresh(user)
        db.refresh(organization)

        return user, organization

    except Exception:
        db.rollback()
        raise


def authenticate_user(
    db: Session,
    email: str,
    password: str,
) -> User | None:

    normalized_email = email.strip().lower()

    user = (
        db.query(User)
        .filter(func.lower(User.email) == normalized_email)
        .first()
    )

    if user is None:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user