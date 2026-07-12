""" Centralized PostgreSQL connection helper. Reads credentials from .env file via python-dotenv. """
import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Return a new psycopg2 connection using .env credentials."""
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 5432)),
        dbname=os.getenv("DB_NAME", "pipeline_db"),
        user=os.getenv("DB_USER", "pipeline_user"),
        password=os.getenv("DB_PASSWORD", ""),
    )
