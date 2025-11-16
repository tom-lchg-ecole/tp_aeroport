import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

USER = os.getenv("user")
PASSWORD = os.getenv("password")
HOST = os.getenv("host")
PORT = os.getenv("port")
DBNAME = os.getenv("dbname")

DATABASE_URL = f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DBNAME}?sslmode=require"
engine = create_engine(DATABASE_URL)

with engine.connect() as conn:
    airlines = conn.execute(text("SELECT COUNT(*) FROM airlines")).scalar()
    airports = conn.execute(text("SELECT COUNT(*) FROM airports")).scalar()
    planes = conn.execute(text("SELECT COUNT(*) FROM planes")).scalar()
    flights = conn.execute(text("SELECT COUNT(*) FROM flights")).scalar()

    print(f"Airlines: {airlines:,}")
    print(f"Airports: {airports:,}")
    print(f"Planes: {planes:,}")
    print(f"Flights: {flights:,}")
