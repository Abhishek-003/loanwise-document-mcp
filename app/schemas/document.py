
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DocumentCreate(BaseModel):
    application_id: str
    file_name: str
    file_type: str
    storage_path: str


class DocumentUploadRequest(BaseModel):
    file_name: str = Field(
        ...,
        min_length=1,
        max_length=255,
    )

    content_type: str = Field(
        default="application/pdf",
    )

    file_size: int = Field(
        ...,
        gt=0,
        le=10 * 1024 * 1024,
    )


class DocumentResponse(BaseModel):
    id: int
    application_id: str
    file_name: str
    file_type: str
    file_size: int
    storage_path: str
    status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
