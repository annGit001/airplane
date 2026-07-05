from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from conf import db_session
from models import Ticket, Race, Place

from schemas.ticket import TicketCreate, TicketResponse

router = APIRouter(prefix="/api/v1/tickets", tags=["tickets"])


@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(payload: TicketCreate, db: AsyncSession = Depends(db_session)):

    race = await db.get(Race, payload.race_id)
    place = await db.get(Place, payload.place_id)

    if not race or not place:
        raise HTTPException(status_code=404, detail="Race or Place not found")

    if place.airplane_id != race.airplane_id:
        raise HTTPException(
            status_code=400,
            detail="Place does not belong to this airplane"
        )

    if not place.is_available:
        raise HTTPException(
            status_code=400,
            detail="Place already booked"
        )

    ticket = Ticket(**payload.model_dump())

    place.is_available = False

    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return ticket


@router.get("/", response_model=list[TicketResponse])
async def get_tickets(db: AsyncSession = Depends(db_session)):
    result = await db.execute(Ticket)
    return result.scalars().all()


@router.get("/{ticket_id}", response_model=TicketResponse)
async def get_ticket(ticket_id: int, db: AsyncSession = Depends(db_session)):

    ticket = await db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    return ticket


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_ticket(ticket_id: int, db: AsyncSession = Depends(db_session)):

    ticket = await db.get(Ticket, ticket_id)

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    place = await db.get(Place, ticket.place_id)
    if place:
        place.is_available = True

    await db.delete(ticket)
    await db.commit()

    return {"message": "Ticket deleted"}