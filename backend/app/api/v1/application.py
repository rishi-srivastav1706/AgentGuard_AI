
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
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
):
    return create_application(db, payload)


@router.get(
    "",
    response_model=list[ApplicationResponse],
)
def list_applications(
    db: Session = Depends(get_db),
):
    return get_applications(db)


@router.get(
    "/{application_id}",
    response_model=ApplicationResponse,
)
def retrieve_application(
    application_id: uuid.UUID,
    db: Session = Depends(get_db),
):
    application = get_application_by_id(db, application_id)

    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )

    return application
