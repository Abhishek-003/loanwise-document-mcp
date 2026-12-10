from app.database.models import Document, DocumentPage
from app.database.session import Base, engine


def main():
    print(Document.__tablename__)  # Confirms the model is registered
    print(DocumentPage.__tablename__)  # Confirms the model is registered
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")


if __name__ == "__main__":
    main()
