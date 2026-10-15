
import os


class GeneralConfig:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY is missing. Check your .env file."
        )

    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://root@localhost/estaura_app_db"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False


class GeneralDevelopment(GeneralConfig):
    DEBUG = True
