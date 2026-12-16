import tomllib
from pathlib import Path

import psycopg
from psycopg.rows import dict_row


SECRETS_PATH = (
    Path(__file__).resolve().parent.parent
    / ".streamlit"
    / "secrets.toml"
)


def get_api_db_connection():
    with open(SECRETS_PATH, "rb") as file:
        secrets = tomllib.load(file)

    db = secrets["postgres"]

    conn = psycopg.connect(
        host=db["host"],
        port=db["port"],
        dbname=db["dbname"],
        user=db["user"],
        password=db["password"],
        row_factory=dict_row
    )

    return conn
def get_api_jwt_secret():
    with open(SECRETS_PATH, "rb") as file:
        secrets = tomllib.load(file)

    return secrets["jwt_secret"]