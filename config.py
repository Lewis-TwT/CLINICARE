
import os
from dotenv import load_dotenv

load_dotenv()

database_url = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:TU_PASSWORD@localhost:5432/clinicare"
)

# Adaptar las direcciones de PostgreSQL de Render a Psycopg 3.
if database_url.startswith("postgres://"):
    database_url = database_url.replace(
        "postgres://",
        "postgresql+psycopg://",
        1
    )
elif database_url.startswith("postgresql://"):
    database_url = database_url.replace(
        "postgresql://",
        "postgresql+psycopg://",
        1
    )


class Config:
    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "clave-temporal-clinicare-cambiar-antes-de-desplegar"
    )

    SQLALCHEMY_DATABASE_URI = database_url

    SQLALCHEMY_TRACK_MODIFICATIONS = False
