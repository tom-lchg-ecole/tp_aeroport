import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.database import create_db_engine, create_db_session
from utils.parsers import parse_nullable_float, parse_nullable_int, parse_datetime
from db.base import create_all_tables
from db.airlines import Airline
from db.airports import Airport
from db.planes import Plane
from db.flights import Flight


class ImportProgress:
    def __init__(self, table_name, progress_interval=1000):
        self.table_name = table_name
        self.progress_interval = progress_interval
        self.total_count = 0
        self.skipped_count = 0

    def increment(self, count=1):
        self.total_count += count
        if self.total_count % self.progress_interval == 0:
            print(f"  [{self.table_name}] {self.total_count:,} lignes importées...")

    def skip(self, count=1):
        self.skipped_count += count

    def summary(self):
        print(f"✓ {self.table_name}: {self.total_count:,} lignes importées", end="")
        if self.skipped_count > 0:
            print(f" ({self.skipped_count:,} ignorées)")
        else:
            print()


def import_airlines(session, csv_path='data/airlines.csv'):
    print("\n=== Import des Airlines ===")
    progress = ImportProgress("Airlines")

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        airlines = []

        for row in reader:
            airline = Airline(
                carrier=row['carrier'],
                name=row['name']
            )
            airlines.append(airline)
            progress.increment()

        session.bulk_save_objects(airlines)
        session.commit()

    progress.summary()
    return progress.total_count


def import_airports(session, csv_path='data/airports.csv'):
    print("\n=== Import des Airports ===")
    progress = ImportProgress("Airports")

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        airports = []

        for row in reader:
            airport = Airport(
                faa=row['faa'],
                name=row['name'],
                lat=parse_nullable_float(row['lat']),
                lon=parse_nullable_float(row['lon']),
                alt=parse_nullable_int(row['alt']),
                tz=parse_nullable_int(row['tz']),
                dst=row['dst'] if row['dst'] else None,
                tzone=row['tzone'] if row['tzone'] else None
            )
            airports.append(airport)
            progress.increment()

        session.bulk_save_objects(airports)
        session.commit()

    progress.summary()
    return progress.total_count


def import_planes(session, csv_path='data/planes.csv'):
    print("\n=== Import des Planes ===")
    progress = ImportProgress("Planes")

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        planes = []

        for row in reader:
            plane = Plane(
                tailnum=row['tailnum'],
                year=parse_nullable_int(row['year']),
                type=row['type'] if row['type'] else None,
                manufacturer=row['manufacturer'] if row['manufacturer'] else None,
                model=row['model'] if row['model'] else None,
                engines=parse_nullable_int(row['engines']),
                seats=parse_nullable_int(row['seats']),
                speed=parse_nullable_int(row['speed']),
                engine=row['engine'] if row['engine'] else None
            )
            planes.append(plane)
            progress.increment()

        session.bulk_save_objects(planes)
        session.commit()

    progress.summary()
    return progress.total_count


def import_flights(session, csv_path='data/flights.csv', batch_size=10000):
    print("\n=== Import des Flights ===")
    progress = ImportProgress("Flights")

    print("Chargement des références valides...")
    valid_carriers = {carrier[0] for carrier in session.query(Airline.carrier).all()}
    valid_airports = {faa[0] for faa in session.query(Airport.faa).all()}
    valid_planes = {tailnum[0] for tailnum in session.query(Plane.tailnum).all()}
    print(f"  - {len(valid_carriers)} compagnies")
    print(f"  - {len(valid_airports)} aéroports")
    print(f"  - {len(valid_planes)} avions")

    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        flights = []

        for row in reader:
            carrier = row['carrier']
            origin = row['origin']
            dest = row['dest']
            tailnum = row['tailnum'] if row['tailnum'] else None

            if carrier not in valid_carriers:
                progress.skip()
                continue
            if origin not in valid_airports:
                progress.skip()
                continue
            if dest not in valid_airports:
                progress.skip()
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
            progress.increment()

            if len(flights) >= batch_size:
                session.bulk_save_objects(flights)
                session.commit()
                flights = []

        if flights:
            session.bulk_save_objects(flights)
            session.commit()

    progress.summary()
    return progress.total_count


def clear_all_data(session):
    print("\n=== Nettoyage des données existantes ===")
    try:
        deleted_flights = session.query(Flight).delete()
        deleted_planes = session.query(Plane).delete()
        deleted_airports = session.query(Airport).delete()
        deleted_airlines = session.query(Airline).delete()
        session.commit()

        print(f"  - {deleted_flights:,} flights supprimés")
        print(f"  - {deleted_planes:,} planes supprimés")
        print(f"  - {deleted_airports:,} airports supprimés")
        print(f"  - {deleted_airlines:,} airlines supprimés")
    except Exception as e:
        session.rollback()
        print(f"⚠ Erreur lors du nettoyage: {e}")
        raise


def main():
    print("=" * 70)
    print("Import de tous les fichiers CSV vers la base de données")
    print("=" * 70)

    engine = create_db_engine(echo=False)
    session = create_db_session(engine)

    try:
        print("\nTest de connexion à la base de données...")
        with engine.connect() as connection:
            print("✓ Connexion réussie!")

        print("\nCréation des tables si nécessaire...")
        create_all_tables(engine)
        print("✓ Tables créées/vérifiées")

        clear_all_data(session)

        stats = {
            'airlines': import_airlines(session),
            'airports': import_airports(session),
            'planes': import_planes(session),
            'flights': import_flights(session)
        }

        print("\n" + "=" * 70)
        print("Résumé de l'import")
        print("=" * 70)
        print(f"Airlines:  {stats['airlines']:>10,}")
        print(f"Airports:  {stats['airports']:>10,}")
        print(f"Planes:    {stats['planes']:>10,}")
        print(f"Flights:   {stats['flights']:>10,}")
        print(f"{'':>11}{'─' * 12}")
        print(f"Total:     {sum(stats.values()):>10,}")
        print("\n✓ Import terminé avec succès!")

    except KeyboardInterrupt:
        print("\n\n⚠ Import interrompu par l'utilisateur")
        session.rollback()
    except Exception as e:
        print(f"\n✗ Erreur lors de l'import: {e}")
        session.rollback()
        raise
    finally:
        session.close()
        print("\nSession fermée.")


if __name__ == "__main__":
    main()
