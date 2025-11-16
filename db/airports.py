from sqlalchemy import Column, String, Integer, Numeric, CheckConstraint
from sqlalchemy.orm import relationship
from .base import Base

class Airport(Base):
    __tablename__ = 'airports'

    faa = Column(
        String(3),
        primary_key=True,
        nullable=False
    )
    name = Column(String(100), nullable=False)
    lat = Column(Numeric(10, 6))
    lon = Column(Numeric(10, 6))
    alt = Column(Integer)
    tz = Column(Integer)
    dst = Column(String(1))
    tzone = Column(String(50))

    departures = relationship("Flight", foreign_keys="Flight.origin", back_populates="origin_airport")
    arrivals = relationship("Flight", foreign_keys="Flight.dest", back_populates="dest_airport")
    weather_records = relationship("Weather", back_populates="airport")

    __table_args__ = (
        CheckConstraint('length(faa) = 3', name='check_faa_length'),
    )

    def __repr__(self):
        return f"<Airport(faa='{self.faa}', name='{self.name}', lat={self.lat}, lon={self.lon})>"
