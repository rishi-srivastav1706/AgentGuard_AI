import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_membership,
    require_membership_roles,
)
from app.db.session import get_db
from app.models.membership import Membership, MembershipRole
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
)
from app.services.application_service import (
    create_application,
    get_application_by_id,
    get_applications,
)

router = APIRouter(
    prefix="/applications",
    tags=["Applications"],
)


@router.post(
    "",
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_application(
    payload: ApplicationCreate,
    db: Session = Depends(get_db),
    membership: Membership = Depends(
        require_membership_roles(
            MembershipRole.OWNER,
            MembershipRole.ADMIN,
            MembershipRole.DEVELOPER,
        )
    ),
):
    return create_application(
        db=db,
        payload=payload,
        organization_id=membership.organization_id,
    )


@router.get(
    "",
    response_model=list[ApplicationResponse],
)
def list_applications(
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership),
):
    return get_applications(
        db=db,
        organization_id=membership.organization_id,
    )


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def retrieve_application(
    application_id: uuid.UUID,
    db: Session = Depends(get_db),
    membership: Membership = Depends(get_current_membership),
):
    application = get_application_by_id(
        db=db,
        application_id=application_id,
        organization_id=membership.organization_id,
    )

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    return application
