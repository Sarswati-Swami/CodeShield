
import os

class Config:

    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "development-secret-key"
    )

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://postgres:your_password@localhost:5432/ai_code_review"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
