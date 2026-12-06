from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.sql import func

from app.database.session import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)

    application_id = Column(String(100), nullable=False, index=True)

    file_name = Column(String(255), nullable=False)

    file_type = Column(String(50), nullable=False)

    storage_path = Column(String(500), nullable=False)

    status = Column(
        String(50),
        nullable=False,
        default="uploaded",
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
