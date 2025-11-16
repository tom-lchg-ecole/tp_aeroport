from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from .base import Base

class Flight(Base):
    __tablename__ = 'flights'

    year = Column(Integer, primary_key=True, nullable=False)
    month = Column(Integer, primary_key=True, nullable=False)
    day = Column(Integer, primary_key=True, nullable=False)
    hour = Column(Integer, primary_key=True, nullable=False)
    carrier = Column(
        String(2),
        ForeignKey('airlines.carrier'),
        primary_key=True,
        nullable=False
    )
    flight = Column(Integer, primary_key=True, nullable=False)

    minute = Column(Integer)
    dep_time = Column(Integer)
    sched_dep_time = Column(Integer)
    dep_delay = Column(Integer)
    arr_time = Column(Integer)
    sched_arr_time = Column(Integer)
    arr_delay = Column(Integer)
    tailnum = Column(String(10), ForeignKey('planes.tailnum'))
    origin = Column(String(3), ForeignKey('airports.faa'), nullable=False)
    dest = Column(String(3), ForeignKey('airports.faa'), nullable=False)
    air_time = Column(Integer)
    distance = Column(Integer)
    time_hour = Column(DateTime)

    airline = relationship("Airline", back_populates="flights")
    plane = relationship("Plane", back_populates="flights")
    origin_airport = relationship("Airport", foreign_keys=[origin], back_populates="departures")
    dest_airport = relationship("Airport", foreign_keys=[dest], back_populates="arrivals")

    __table_args__ = (
        CheckConstraint('year >= 2000 AND year <= 2100', name='check_flight_year_range'),
        CheckConstraint('month >= 1 AND month <= 12', name='check_flight_month_range'),
        CheckConstraint('day >= 1 AND day <= 31', name='check_flight_day_range'),
        CheckConstraint('hour >= 0 AND hour <= 23', name='check_flight_hour_range'),
        CheckConstraint('minute >= 0 AND minute <= 59', name='check_minute_range'),
        CheckConstraint('length(carrier) = 2', name='check_flight_carrier_length'),
        CheckConstraint('length(origin) = 3', name='check_flight_origin_length'),
        CheckConstraint('length(dest) = 3', name='check_flight_dest_length'),
        Index('idx_flights_date', 'year', 'month', 'day'),
        Index('idx_flights_carrier', 'carrier'),
        Index('idx_flights_origin', 'origin'),
        Index('idx_flights_dest', 'dest'),
        Index('idx_flights_tailnum', 'tailnum'),
        Index('idx_flights_time_hour', 'time_hour'),
    )

    def __repr__(self):
        return f"<Flight(carrier='{self.carrier}', flight={self.flight}, {self.origin}->{self.dest}, date={self.year}-{self.month}-{self.day})>"
