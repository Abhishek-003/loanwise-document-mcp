
from sqlalchemy.orm import Session

from app.database.models import Document, DocumentPage


def get_document_for_processing(
    db: Session,
    document_id: int,
) -> Document | None:
    return (
        db.query(Document)
        .filter(Document.id == document_id)
        .first()
    )


def update_document_status(
    db: Session,
    document: Document,
    status: str,
) -> None:
    document.status = status
    db.commit()


def save_extracted_pages(
    db: Session,
    document_id: int,
    pages: list[dict],
) -> None:
    try:
        # Remove previously extracted pages.
        # This makes reprocessing safe from duplicate page records.
        db.query(DocumentPage).filter(
            DocumentPage.document_id == document_id
        ).delete(synchronize_session=False)

        
        page_records = [
            DocumentPage(
                document_id=document_id,
                page_number=page["page_number"],
                extracted_text=page["text"],
                char_count=page["char_count"],
                extraction_method=page["extraction_method"],
            )
            for page in pages
        ]


        db.add_all(page_records)
        db.commit()

    except Exception:
        db.rollback()
        raise
