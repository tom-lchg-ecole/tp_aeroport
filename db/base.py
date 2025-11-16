from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

def get_engine(database_url: str = "postgresql://localhost/aeroport"):
    return create_engine(database_url, echo=True)

def get_session(engine):
    Session = sessionmaker(bind=engine)
    return Session()

def create_all_tables(engine):
    Base.metadata.create_all(engine)
