from uuid import UUID

from sqlalchemy.orm import Session

from app.models.application import Application
from app.schemas.application import ApplicationCreate


def create_application(
    db: Session,
    payload: ApplicationCreate,
    organization_id: UUID,
) -> Application:
    application = Application(
        organization_id=organization_id,
        name=payload.name,
        description=payload.description,
        framework=payload.framework.lower(),
        environment=payload.environment.lower(),
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    return application


def get_applications(
    db: Session,
    organization_id: UUID,
) -> list[Application]:
    return (
        db.query(Application)
        .filter(Application.organization_id == organization_id)
        .order_by(Application.created_at.desc())
        .all()
    )


def get_application_by_id(
    db: Session,
    application_id: UUID,
    organization_id: UUID,
) -> Application | None:
    return (
        db.query(Application)
        .filter(
            Application.id == application_id,
            Application.organization_id == organization_id,
        )
        .first()
    )
