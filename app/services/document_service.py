
import uuid

from procrastinate.exceptions import AlreadyEnqueued
from sqlalchemy.orm import Session

from app.database.models import Document
from app.services.storage.s3_service import s3_storage
from app.workers.document_worker import process_document


def get_document(
    db: Session,
    document_id: int,
):
    return (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )


def list_documents(
    db: Session,
    application_id: str,
):
    return (
        db.query(Document)
        .filter(Document.application_id == application_id)
        .all()
    )


def get_document_by_idempotency_key(
    db: Session,
    application_id: str,
    idempotency_key: str,
):
    return (
        db.query(Document)
        .filter(
            Document.application_id == application_id,
            Document.idempotency_key == idempotency_key,
        )
        .first()
    )



async def initiate_document_upload(
    db: Session,
    application_id: str,
    file_name: str,
    content_type: str,
    file_size: int,
    idempotency_key: str,
):
    """
    Create document metadata and generate a presigned S3 upload URL.
    """

    # 1. Check for an existing request with the same idempotency key
    existing_document = get_document_by_idempotency_key(
        db,
        application_id,
        idempotency_key,
    )

    if existing_document is not None:
        # Ensure the same key is not reused for a different file
        if (
            existing_document.file_name != file_name
            or existing_document.file_type != content_type
            or existing_document.file_size != file_size
        ):
            raise ValueError(
                "Idempotency key was already used with different file details"
            )

        # Generate a fresh URL for the existing storage path
        upload_url = await s3_storage.generate_upload_url(
            storage_path=existing_document.storage_path,
            content_type=existing_document.file_type,
        )

        return existing_document, upload_url

    # 2. Generate a unique S3 object key
    document_uuid = uuid.uuid4()

    storage_path = (
        f"applications/{application_id}/documents/"
        f"{document_uuid}.pdf"
    )

    # 3. Generate the presigned upload URL
    upload_url = await s3_storage.generate_upload_url(
        storage_path=storage_path,
        content_type=content_type,
    )

    try:
        # 4. Create document metadata in PostgreSQL
        document = Document(
            application_id=application_id,
            idempotency_key=idempotency_key,
            file_name=file_name,
            file_type=content_type,
            file_size=file_size,
            storage_path=storage_path,
            status="PENDING_UPLOAD",
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        return document, upload_url

    except Exception:
        db.rollback()
        raise



async def delete_document(
    db: Session,
    document_id: int,
):
    """
    Delete document from S3 and PostgreSQL.
    """

    document = get_document(db, document_id)

    if document is None:
        return None

    # Delete from S3 first
    await s3_storage.delete_file(
        document.storage_path
    )

    try:
        db.delete(document)
        db.commit()

        return document

    except Exception:
        db.rollback()
        raise



async def complete_document_upload(
    db,
    document_id: int,
):
    document = get_document(db, document_id)

    if document is None:
        return None

    if document.status not in {"PENDING_UPLOAD", "UPLOADED"}:
        raise ValueError("Document is not awaiting upload")

    if document.status == "PENDING_UPLOAD":
        metadata = await s3_storage.get_object_metadata(
            document.storage_path
        )

        if metadata is None:
            raise ValueError("Uploaded file not found in S3")

        if metadata["ContentLength"] != document.file_size:
            raise ValueError("Uploaded file size does not match")

        if metadata.get("ContentType") != document.file_type:
            raise ValueError("Uploaded file content type does not match")

        try:
            document.status = "UPLOADED"
            db.commit()
            db.refresh(document)

        except Exception:
            db.rollback()
            raise

    # Enqueue document processing after committing the DB transaction.
    try:
        await process_document.configure(
            queueing_lock=f"process-document-{document.id}",
        ).defer_async(document_id=document.id)
    except AlreadyEnqueued:
        pass

    return document
