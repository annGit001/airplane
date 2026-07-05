from pydantic import BaseModel, Field

class AirportBase(BaseModel):
    city: str
    airport_name: str
    terminal_count: int = Field(..., ge=1)
    gate_count: int = Field(..., ge=1)

class AirportCreate(AirportBase):
    pass


class AirportUpdate(BaseModel):
    city: str | None = None
    airport_name: str | None = None
    terminal_count: int | None = None
    gate_count: int | None = None


class AirportResponse(AirportBase):
    id: int