from db.base import create_all_tables, get_session
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from db.airlines import Airline

load_dotenv()

USER = os.getenv("user")
PASSWORD = os.getenv("password")
HOST = os.getenv("host")
PORT = os.getenv("port")
DBNAME = os.getenv("dbname")

DATABASE_URL = f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DBNAME}?sslmode=require"

engine = create_engine(DATABASE_URL)

try:
    with engine.connect() as connection:
        print("Connection successful!")
except Exception as e:
    print(f"Failed to connect: {e}")

session = get_session(engine)

test_airline = Airline(
    carrier="TS",
    name="Test Airlines"
)

session.add(test_airline)
session.commit()