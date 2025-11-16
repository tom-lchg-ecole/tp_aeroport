from sqlalchemy import Column, String, Integer, Numeric, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from .base import Base

class Weather(Base):
    __tablename__ = 'weather'

    origin = Column(
        String(3),
        ForeignKey('airports.faa'),
        primary_key=True,
        nullable=False
    )
    year = Column(Integer, primary_key=True, nullable=False)
    month = Column(Integer, primary_key=True, nullable=False)
    day = Column(Integer, primary_key=True, nullable=False)
    hour = Column(Integer, primary_key=True, nullable=False)

    temp = Column(Numeric(5, 2))
    dewp = Column(Numeric(5, 2))
    humid = Column(Numeric(5, 2))
    wind_dir = Column(Integer)
    wind_speed = Column(Numeric(6, 2))
    wind_gust = Column(Numeric(6, 2))
    precip = Column(Numeric(6, 2))
    pressure = Column(Numeric(7, 2))
    visib = Column(Numeric(5, 2))
    time_hour = Column(DateTime)

    airport = relationship("Airport", back_populates="weather_records")

    __table_args__ = (
        CheckConstraint('length(origin) = 3', name='check_origin_length'),
        CheckConstraint('year >= 2000 AND year <= 2100', name='check_year_range'),
        CheckConstraint('month >= 1 AND month <= 12', name='check_month_range'),
        CheckConstraint('day >= 1 AND day <= 31', name='check_day_range'),
        CheckConstraint('hour >= 0 AND hour <= 23', name='check_hour_range'),
        CheckConstraint('wind_dir >= 0 AND wind_dir <= 360', name='check_wind_dir_range'),
    )

    def __repr__(self):
        return f"<Weather(origin='{self.origin}', date={self.year}-{self.month}-{self.day} {self.hour}:00, temp={self.temp})>"
