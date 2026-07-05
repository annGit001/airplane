from pydantic import BaseModel


class TicketBase(BaseModel):
    race_id: int
    place_id: int


class TicketCreate(TicketBase):
    pass


class TicketResponse(TicketBase):
    id: int