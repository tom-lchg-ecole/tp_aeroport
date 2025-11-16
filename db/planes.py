from sqlalchemy import Column, String, Integer, CheckConstraint
from sqlalchemy.orm import relationship
from .base import Base

class Plane(Base):
    __tablename__ = 'planes'

    tailnum = Column(
        String(10),
        primary_key=True,
        nullable=False
    )
    year = Column(Integer)
    type = Column(String(50))
    manufacturer = Column(String(50))
    model = Column(String(50))
    engines = Column(Integer)
    seats = Column(Integer)
    speed = Column(Integer)
    engine = Column(String(50))

    flights = relationship("Flight", back_populates="plane")

    __table_args__ = (
        CheckConstraint('length(tailnum) >= 3', name='check_tailnum_length'),
    )

    def __repr__(self):
        return f"<Plane(tailnum='{self.tailnum}', manufacturer='{self.manufacturer}', model='{self.model}')>"
