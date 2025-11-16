import csv
import os
from datetime import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

from db.base import create_all_tables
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

create_all_tables(engine)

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


def clear_all_data():
    print("\n=== Clearing all data ===")
    try:
        deleted_flights = session.query(Flight).delete()
        deleted_planes = session.query(Plane).delete()
        deleted_airports = session.query(Airport).delete()
        deleted_airlines = session.query(Airline).delete()
        session.commit()
        print(f"✓ Cleared {deleted_flights} flights, {deleted_planes} planes, {deleted_airports} airports, {deleted_airlines} airlines")
    except Exception as e:
        session.rollback()
        print(f"⚠ Error: {e}")


def import_airlines():
    print("\n=== Importing Airlines ===")
    with open('data/airlines.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        airlines = [Airline(carrier=row['carrier'], name=row['name']) for row in reader]
        session.bulk_save_objects(airlines)
        session.commit()
        print(f"✓ Imported {len(airlines)} airlines")
    return len(airlines)


def import_airports():
    print("\n=== Importing Airports ===")
    with open('data/airports.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        airports = []
        for row in reader:
            airports.append(Airport(
                faa=row['faa'],
                name=row['name'],
                lat=parse_nullable_float(row['lat']),
                lon=parse_nullable_float(row['lon']),
                alt=parse_nullable_int(row['alt']),
                tz=parse_nullable_int(row['tz']),
                dst=row['dst'] if row['dst'] else None,
                tzone=row['tzone'] if row['tzone'] else None
            ))
        session.bulk_save_objects(airports)
        session.commit()
        print(f"✓ Imported {len(airports)} airports")
    return len(airports)


def import_planes():
    print("\n=== Importing Planes ===")
    with open('data/planes.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        planes = []
        for row in reader:
            planes.append(Plane(
                tailnum=row['tailnum'],
                year=parse_nullable_int(row['year']),
                type=row['type'] if row['type'] else None,
                manufacturer=row['manufacturer'] if row['manufacturer'] else None,
                model=row['model'] if row['model'] else None,
                engines=parse_nullable_int(row['engines']),
                seats=parse_nullable_int(row['seats']),
                speed=parse_nullable_int(row['speed']),
                engine=row['engine'] if row['engine'] else None
            ))
        session.bulk_save_objects(planes)
        session.commit()
        print(f"✓ Imported {len(planes)} planes")
    return len(planes)


def import_flights_optimized(batch_size=50000):
    print("\n=== Importing Flights ===")

    print("Loading valid references...")
    valid_carriers = {carrier[0] for carrier in session.query(Airline.carrier).all()}
    valid_airports = {faa[0] for faa in session.query(Airport.faa).all()}
    valid_planes = {tailnum[0] for tailnum in session.query(Plane.tailnum).all()}

    with open('data/flights.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        flights = []
        total = 0
        skipped = 0
        batch = 0

        for row in reader:
            carrier = row['carrier']
            origin = row['origin']
            dest = row['dest']
            tailnum = row['tailnum'] if row['tailnum'] else None

            if carrier not in valid_carriers or origin not in valid_airports or dest not in valid_airports:
                skipped += 1
                continue

            if tailnum and tailnum not in valid_planes:
                tailnum = None

            flights.append(Flight(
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
            ))

            if len(flights) >= batch_size:
                session.bulk_save_objects(flights)
                session.commit()
                batch += 1
                total += len(flights)
                print(f"  Batch {batch}: {total:,} flights imported...")
                flights = []

        if flights:
            session.bulk_save_objects(flights)
            session.commit()
            total += len(flights)

        if skipped > 0:
            print(f"⚠ Skipped {skipped:,} flights with invalid references")
        print(f"✓ Imported {total:,} flights total")

    return total


def main():
    print("=" * 60)
    print("Full CSV Import to Supabase (with data clearing)")
    print("=" * 60)

    try:
        clear_all_data()

        stats = {
            'airlines': import_airlines(),
            'airports': import_airports(),
            'planes': import_planes(),
            'flights': import_flights_optimized()
        }

        print("\n" + "=" * 60)
        print("Import Complete!")
        print("=" * 60)
        print(f"Airlines:  {stats['airlines']:,}")
        print(f"Airports:  {stats['airports']:,}")
        print(f"Planes:    {stats['planes']:,}")
        print(f"Flights:   {stats['flights']:,}")

    except KeyboardInterrupt:
        print("\n\nImport interrupted.")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        session.rollback()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    main()
