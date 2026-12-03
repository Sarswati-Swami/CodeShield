from app import app
from database import db

with app.app_context():

    try:
        db.session.execute(db.text("SELECT 1"))

        print("PostgreSQL connection successful!")

        print(
            "Database:",
            db.session.execute(
                db.text("SELECT current_database()")
            ).scalar()
        )

    except Exception as error:

        print("Database connection failed!")
        print(error)

    finally:
        db.session.remove()