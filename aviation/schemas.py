from decimal import Decimal
from pydantic import BaseModel, Field
from helper.enums import Sections


class PlaceBase(BaseModel):
    section: Sections
    seat_place:int = Field(...,gt=0, le=10 , description = "Seat must be between 1 and 10")
    is_available:bool = True

class PlaceCreate(PlaceBase):
    pass

class PlaceResponse(PlaceBase):
    id: int
    airplane_id: int


class AirplaneBase(BaseModel):
    airplane_model: str = Field(..., max_length=150)
    total_capacity: int
    gas_tank_size: int = Field(..., gt=0)
    horsepower: Decimal | None = Field(None, gt=0)
    max_speed: Decimal | None = None

class AirplaneCreate(AirplaneBase):
    places: list[PlaceCreate] = []


class AirplaneUpdate(AirplaneBase):
    places: list[PlaceCreate] = Field(None)
    airplane_model: str = Field(None, max_length=150)
    total_capacity: int
    gas_tank_size: int = Field(None, gt=0)


class AirplaneDelete(AirplaneBase):
    pass

class AirplaneResponse(AirplaneBase):
    id: int
    places: list[PlaceResponse] = []

