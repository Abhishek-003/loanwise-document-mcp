
from sqlalchemy.orm import Session

from app.database.models import Document


def create_document(
    db: Session,
    application_id: str,
    file_name: str,
    file_type: str,
    storage_path: str,
):
    document = Document(
        application_id=application_id,
        file_name=file_name,
        file_type=file_type,
        storage_path=storage_path,
    )

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_document(db: Session, document_id: int):
    return db.query(Document).filter(
        Document.id == document_id
    ).first()


def list_documents(db: Session, application_id: str):
    return db.query(Document).filter(
        Document.application_id == application_id
    ).all()


def delete_document(db: Session, document_id: int):
    document = get_document(db, document_id)

    if document is None:
        return None

    db.delete(document)
    db.commit()

    return document
