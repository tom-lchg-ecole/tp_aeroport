import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()


def get_database_url():
    user = os.getenv("user")
    password = os.getenv("password")
    host = os.getenv("host")
    port = os.getenv("port")
    dbname = os.getenv("dbname")

    return f"postgresql+psycopg2://{user}:{password}@{host}:{port}/{dbname}?sslmode=require"


def create_db_engine(echo=False):
    database_url = get_database_url()
    return create_engine(database_url, echo=echo)


def create_db_session(engine):
    Session = sessionmaker(bind=engine)
    return Session()
