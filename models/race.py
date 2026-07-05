from __future__ import annotations

from datetime import date
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

#from models import Airport
#from models.aviation import Airplane
from models.base import Model
#from models.aviation import Airplane

class Race(Model):
    from_airport_id: Mapped[int] = mapped_column(ForeignKey("airports.id"))
    to_airport_id: Mapped[int] = mapped_column(ForeignKey("airports.id"))
    airplane_id: Mapped[int] = mapped_column(ForeignKey("airplanes.id"))
    duration: Mapped[int] =  mapped_column()
    flight_date: Mapped[date]  = mapped_column()

    from_airport: Mapped["Airport"] = relationship(
        foreign_keys=[from_airport_id],
        back_populates="outgoing_races"
    )

    to_airport: Mapped["Airport"] = relationship(
        foreign_keys=[to_airport_id],
        back_populates="incoming_races"
    )
    airplane: Mapped["Airplane"] = relationship(
        back_populates="races"
    )
    tickets: Mapped[list["Ticket"]] = relationship(back_populates="race")