from sqlalchemy import text

from app.database.session import engine


def main():
    try:
        with engine.connect() as connection:
            result = connection.execute(
                text("SELECT current_database(), current_user")
            )

            database, user = result.fetchone()

            print("Database connection successful!")
            print(f"Database: {database}")
            print(f"User: {user}")

    except Exception as exc:
        print(f"Database connection failed: {exc}")
        raise


if __name__ == "__main__":
    main()