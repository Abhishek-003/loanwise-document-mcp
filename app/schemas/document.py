
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DocumentCreate(BaseModel):
    application_id: str
    file_name: str
    file_type: str
    storage_path: str


class DocumentResponse(BaseModel):
    id: int
    application_id: str
    file_name: str
    file_type: str
    storage_path: str
    status: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
