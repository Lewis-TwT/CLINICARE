
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "clave-temporal-clinicare-cambiar-antes-de-desplegar"
    )

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://postgres:TU_PASSWORD@localhost:5432/clinicare"
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
