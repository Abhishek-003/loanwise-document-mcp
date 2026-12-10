
import logging
import re
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    Header,
    HTTPException,
    status,
)
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.document import (
    DocumentResponse,
    DocumentUploadRequest,
)
from app.services.document_service import (
    complete_document_upload,
    get_document,
    initiate_document_upload,
    list_documents,
)

router = APIRouter(prefix="/documents", tags=["Documents"])
logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post(
    "/upload/initiate",
    status_code=status.HTTP_201_CREATED,
)
async def initiate_upload_endpoint(
    request: DocumentUploadRequest,
    application_id: str,
    idempotency_key: str = Header(
        ...,
        alias="Idempotency-Key",
    ),
    db: Session = Depends(get_db),
):
    # 1. Validate application ID
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,100}", application_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid application ID",
        )

    # 2. Validate idempotency key
    if not idempotency_key.strip() or len(idempotency_key) > 255:
        raise HTTPException(
            status_code=400,
            detail="Invalid idempotency key",
        )

    # 3. Validate filename
    if Path(request.file_name).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported",
        )

    # 4. Validate content type
    if request.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only application/pdf is supported",
        )

    # 5. Validate file size
    if request.file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 10 MB limit",
        )

    try:
        document, upload_url = await initiate_document_upload(
            db=db,
            application_id=application_id,
            file_name=request.file_name,
            content_type=request.content_type,
            file_size=request.file_size,
            idempotency_key=idempotency_key,
        )

        return {
            "document": DocumentResponse.model_validate(
                document,
            ),
            "upload_url": upload_url,
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Could not initiate document upload",
        ) from exc


@router.get("/{document_id}", response_model=DocumentResponse)
def get_document_endpoint(
    document_id: int,
    db: Session = Depends(get_db),
):
    document = get_document(db, document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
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




@router.post(
    "/{document_id}/upload/complete",
    response_model=DocumentResponse,
)
async def complete_upload_endpoint(
    document_id: int,
    db: Session = Depends(get_db),
):
    try:
        document = await complete_document_upload(
            db=db,
            document_id=document_id,
        )

        if document is None:
            raise HTTPException(
                status_code=404,
                detail="Document not found",
            )

        return document

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception(
            "Could not complete document upload for document_id=%s",
            document_id,
        )
        raise HTTPException(
            status_code=500,
            detail="Could not complete document upload",
        ) from exc




