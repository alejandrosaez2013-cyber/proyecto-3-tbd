#Solo cambie la base de datos a CementerioM

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.engine import URL


url_object = URL.create(
    "postgresql+psycopg",
    username="postgres",
    password="ale",  # No manual escaping needed
    port=5433,
    host="localhost",
    database="CementerioM"
)

DB_URL = "postgresql+psycopg//postgres:ale@localhost:5172/CementerioM"

engine = create_engine(url_object)
Session = sessionmaker(engine)

class Base(DeclarativeBase):
    pass


def get_db():
    db = Session()
    try:
        yield db 
    finally:
        db.close()