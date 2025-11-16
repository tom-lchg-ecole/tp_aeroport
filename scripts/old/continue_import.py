import csv
import os
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from db.airlines import Airline
from db.airports import Airport
from db.planes import Plane
from db.flights import Flight

load_dotenv()

USER = os.getenv("user")
PASSWORD = os.getenv("password")
HOST = os.getenv("host")
PORT = os.getenv("port")
DBNAME = os.getenv("dbname")

DATABASE_URL = f"postgresql+psycopg2://{USER}:{PASSWORD}@{HOST}:{PORT}/{DBNAME}?sslmode=require"
engine = create_engine(DATABASE_URL, echo=False)

Session = sessionmaker(bind=engine)
session = Session()


def parse_nullable_float(value):
    if not value or value.strip() == '':
        return None
    try:
        return float(value)
    except ValueError:
        return None


def parse_nullable_int(value):
    if not value or value.strip() == '':
        return None
    try:
        return int(float(value))
    except ValueError:
        return None


def parse_datetime(value):
    if not value or value.strip() == '':
        return None
    try:
        return datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError:
        return None


def continue_import_flights(batch_size=10000):
    print("\n=== Importation des flights ===")

    print("chargement...")
    valid_carriers = {carrier[0] for carrier in session.query(Airline.carrier).all()}
    valid_airports = {faa[0] for faa in session.query(Airport.faa).all()}
    valid_planes = {tailnum[0] for tailnum in session.query(Plane.tailnum).all()}

    existing_count = session.query(Flight).count()
    print(f"Current flights in database: {existing_count:,}")

    with open('data/flights.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        flights = []
        total_imported = 0
        skipped_count = 0
        batch_count = 0
        row_num = 0

        for row in reader:
            row_num += 1

            if row_num <= existing_count:
                continue

            carrier = row['carrier']
            origin = row['origin']
            dest = row['dest']
            tailnum = row['tailnum'] if row['tailnum'] else None

            if carrier not in valid_carriers or origin not in valid_airports or dest not in valid_airports:
                skipped_count += 1
                continue

            if tailnum and tailnum not in valid_planes:
                tailnum = None

            flight = Flight(
                year=int(row['year']),
                month=int(row['month']),
                day=int(row['day']),
                hour=int(row['hour']),
                minute=parse_nullable_int(row['minute']),
                carrier=carrier,
                flight=int(row['flight']),
                dep_time=parse_nullable_int(row['dep_time']),
                sched_dep_time=parse_nullable_int(row['sched_dep_time']),
                dep_delay=parse_nullable_int(row['dep_delay']),
                arr_time=parse_nullable_int(row['arr_time']),
                sched_arr_time=parse_nullable_int(row['sched_arr_time']),
                arr_delay=parse_nullable_int(row['arr_delay']),
                tailnum=tailnum,
                origin=origin,
                dest=dest,
                air_time=parse_nullable_int(row['air_time']),
                distance=parse_nullable_int(row['distance']),
                time_hour=parse_datetime(row['time_hour'])
            )
            flights.append(flight)

            if len(flights) >= batch_size:
                try:
                    session.bulk_save_objects(flights)
                    session.commit()
                    batch_count += 1
                    total_imported += len(flights)
                    print(f"  Batch {batch_count}: {total_imported:,} new flights imported (total: {existing_count + total_imported:,})")
                    flights = []
                except Exception as e:
                    print(f"Error in batch: {e}")
                    session.rollback()
                    break

        if flights:
            try:
                session.bulk_save_objects(flights)
                session.commit()
                total_imported += len(flights)
            except Exception as e:
                print(f"Error in final batch: {e}")
                session.rollback()

        if skipped_count > 0:
            print(f"⚠ Skipped {skipped_count:,} flights with invalid references")
        print(f"✓ Imported {total_imported:,} new flights")
        print(f"✓ Total flights in database: {existing_count + total_imported:,}")

    return total_imported


if __name__ == "__main__":
    try:
        continue_import_flights()
    except KeyboardInterrupt:
        print("\n\nImport interrupted by user. You can run this script again to continue.")
    except Exception as e:
        print(f"\n✗ Error: {e}")
    finally:
        session.close()
