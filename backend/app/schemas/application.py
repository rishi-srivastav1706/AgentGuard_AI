
import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.application import ApplicationStatus


class ApplicationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    framework: str = Field(min_length=2, max_length=50)
    environment: str = Field(
        default="development",
        min_length=2,
        max_length=50,
    )


class ApplicationResponse(BaseModel):
    id: uuid.UUID
    name: str
    description: str | None
    framework: str
    environment: str
    status: ApplicationStatus
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
