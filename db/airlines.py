from sqlalchemy import Column, String, CheckConstraint
from sqlalchemy.orm import relationship
from .base import Base

class Airline(Base):
    __tablename__ = 'airlines'

    carrier = Column(
        String(2),
        primary_key=True,
        nullable=False
    )
    name = Column(String(100), nullable=False)

    flights = relationship("Flight", back_populates="airline")

    __table_args__ = (
        CheckConstraint('length(carrier) = 2', name='check_carrier_length'),
    )

    def __repr__(self):
        return f"<Airline(carrier='{self.carrier}', name='{self.name}')>"
