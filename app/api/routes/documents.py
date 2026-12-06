
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.document import DocumentCreate, DocumentResponse
from app.services.document_service import (
    create_document,
    get_document,
    list_documents,
)

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post(
    "/",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_document_endpoint(
    document_data: DocumentCreate,
    db: Session = Depends(get_db),
):
    return create_document(
        db=db,
        application_id=document_data.application_id,
        file_name=document_data.file_name,
        file_type=document_data.file_type,
        storage_path=document_data.storage_path,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_endpoint(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = get_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found",
        )

    return document


@router.get(
    "/application/{application_id}",
    response_model=list[DocumentResponse],
)
def list_documents_endpoint(
    application_id: str,
    db: Session = Depends(get_db),
):
    return list_documents(db, application_id)
