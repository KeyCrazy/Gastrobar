import os
import psycopg2
from pgvector.psycopg2 import register_vector


def get_conn():
    url = os.getenv(
        "DATABASE_URL",
        "postgresql://estudiante:gastrobar.123@localhost:5434/gastrobar",
    )
    conn = psycopg2.connect(url)
    register_vector(conn)
    return conn
