from __future__ import annotations
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from models.base import Model
#from models.race import Race

class Airport(Model):
    city:Mapped[str] = mapped_column(String(100))
    airport_name:Mapped[str] = mapped_column(String(100))
    terminal_count:Mapped[int]
    gate_count:Mapped[int]

    outgoing_races: Mapped[list["Race"]] = relationship(
        foreign_keys="Race.from_airport_id",
        back_populates="from_airport"
    )

    incoming_races: Mapped[list["Race"]] = relationship(
        foreign_keys="Race.to_airport_id",
        back_populates="to_airport"
    )

