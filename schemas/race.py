from datetime import date
from pydantic import BaseModel


class RaceBase(BaseModel):
    from_airport_id: int
    to_airport_id: int
    airplane_id: int
    duration: int
    flight_date: date


class RaceCreate(RaceBase):
    pass


class RaceUpdate(BaseModel):
    from_airport_id: int | None = None
    to_airport_id: int | None = None
    airplane_id: int | None = None
    duration: int | None = None
    flight_date: date | None = None


class RaceResponse(RaceBase):
    id: int