
from sqlalchemy.exc import SQLAlchemyError

from app.database.session import SessionLocal
from app.queue.app import app
from app.services.document.pdf_extractor import extract_pdf_text
from app.services.document.processor import (
    get_document_for_processing,
    save_extracted_pages,
    update_document_status,
)
from app.services.storage.s3_service import s3_storage


@app.task
async def process_document(document_id: int):
    """
    Downloads a document from S3, extracts its text,
    and saves the extracted pages in PostgreSQL.
    """

    db = SessionLocal()

    try:
        # 1. Fetch document metadata
        document = get_document_for_processing(
            db,
            document_id,
        )

        if document is None:
            raise ValueError(
                f"Document {document_id} not found"
            )

        # 2. Mark document as processing
        update_document_status(
            db,
            document,
            "PROCESSING",
        )

        # 3. Download PDF from S3
        pdf_bytes = await s3_storage.download_file(
            document.storage_path
        )

        # 4. Validate PDF signature
        if not pdf_bytes.startswith(b"%PDF-"):
            raise ValueError(
                "Uploaded file is not a valid PDF"
            )

        # 5. Extract text page by page
        pages = extract_pdf_text(pdf_bytes)

        if not pages:
            raise ValueError(
                "No pages found in the PDF"
            )

        # 6. Save extracted pages
        save_extracted_pages(
            db,
            document_id,
            pages,
        )

        # 7. Mark document as successfully processed
        update_document_status(
            db,
            document,
            "EXTRACTED",
        )

        print(
            f"Document {document_id} processed successfully. "
            f"Extracted {len(pages)} pages."
        )

    except (ValueError, RuntimeError, SQLAlchemyError):
        db.rollback()

        # Mark the document as FAILED if processing fails.
        try:
            failed_document = get_document_for_processing(
                db,
                document_id,
            )

            if failed_document is not None:
                update_document_status(
                    db,
                    failed_document,
                    "FAILED",
                )

        except SQLAlchemyError:
            db.rollback()

        raise

    finally:
        db.close()
