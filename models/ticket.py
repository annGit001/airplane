from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Model


class Ticket(Model):
    race_id: Mapped[int] = mapped_column(ForeignKey("races.id"))
    place_id: Mapped[int] = mapped_column(ForeignKey("places.id"))

    race: Mapped["Race"] = relationship()
    place: Mapped["Place"] = relationship()