from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from conf import db_session
from models.airport import Airport
from schemas.airport import AirportCreate, AirportResponse, AirportUpdate

router = APIRouter(prefix="/api/v1/airports", tags=["airports"])

@router.post("/", response_model=AirportResponse)
async def create_airport(payload: AirportCreate, db: AsyncSession = Depends(db_session)):
    db_airport = Airport(**payload.model_dump())
    db.add(db_airport)
    await db.commit()
    await db.refresh(db_airport)
    return db_airport

@router.get("/", response_model=list[AirportResponse])
async def get_airpots(db: AsyncSession = Depends(db_session)):
    result = await db.execute(select(Airport))
    return result.scalars().all()

@router.get("/{airport_id}", response_model=AirportResponse)
async def get_airport(airport_id: int, db: AsyncSession = Depends(db_session)):
    airport = await db.get(Airport, airport_id)

    if not airport:
        raise HTTPException(status_code=404, detail="Airport not found")
    return airport

@router.patch("/{airport_id}", response_model=AirportResponse)
async def update_airport(airport_id : int, payload: AirportUpdate, db: AsyncSession = Depends(db_session)):
    airport = await db.get(Airport, airport_id)
    if not airport:
        raise HTTPException(status_code=404, detail="Airport not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(airport, key, value)
    await db.commit()
    await db.refresh(airport)
    return airport

@router.delete("/{airport_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_airport(airport_id: int, db: AsyncSession = Depends(db_session)):
    airport = await db.get(Airport, airport_id)
    if not airport:
        raise HTTPException(status_code=404, detail="Airport not found")
    await db.delete(airport)
    await db.commit()

    return {"message": "Airport deleted"}
