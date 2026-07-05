from __future__ import annotations
from decimal import Decimal
from sqlalchemy import String, Numeric, CheckConstraint, Text, ForeignKey, BIGINT
from sqlalchemy.orm import mapped_column, Mapped, relationship

from helper.enums import Sections
from models.base import Model
#from models.race import Race


class Airplane(Model):
    __table_args__ = (
        CheckConstraint("horsepower > 0", name="horsepower_positive"),
        CheckConstraint("gas_tank_size > 0", name="gas_tank_size_positive"),
    )

    airplane_model: Mapped[str] = mapped_column(String(150))
    total_capacity: Mapped[int]
    gas_tank_size: Mapped[int]

    horsepower: Mapped[Decimal | None] = mapped_column(
        Numeric(precision=10, scale=3),
        nullable=True
    )
    max_speed: Mapped[Decimal | None] = mapped_column(
        Numeric(precision=15, scale=3)
    )
    places: Mapped[list["Place"]] = relationship(back_populates="airplane",
                                                 cascade="all, delete-orphan")

    races: Mapped[list["Race"]] = relationship(
        back_populates="airplane"
    )



class Place(Model):
    __table_args__ = (
        CheckConstraint("seat_place > 0 AND seat_place <=10", name="seat_place_range"),
    )
    section: Mapped[Sections]
    seat_place: Mapped[int]
    is_available: Mapped[bool] = mapped_column(default=True, server_default="true")
    airplane_id: Mapped[int] = mapped_column(BIGINT, ForeignKey("airplanes.id", ondelete="CASCADE"))
    airplane: Mapped[Airplane] = relationship(back_populates="places")
    ticket: Mapped["Ticket"] = relationship(back_populates="place", uselist=False)

