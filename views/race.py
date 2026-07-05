from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from models import Race, Airport, Airplane
from conf import db_session
from schemas.race import RaceCreate, RaceResponse, RaceUpdate

router = APIRouter(prefix="/api/v1/races", tags=["races"])


@router.post("/", response_model=RaceResponse, status_code=201)
async def create_race(payload: RaceCreate, db: AsyncSession = Depends(db_session)):

    from_airport = await db.get(Airport, payload.from_airport_id)
    to_airport = await db.get(Airport, payload.to_airport_id)
    airplane = await db.get(Airplane, payload.airplane_id)

    if not from_airport or not to_airport or not airplane:
        raise HTTPException(404, "Invalid airport or airplane")

    race = Race(**payload.model_dump())

    db.add(race)
    await db.commit()
    await db.refresh(race)

    return race


@router.get("/", response_model=list[RaceResponse])
async def get_races(db: AsyncSession = Depends(db_session)):
    result = await db.execute(select(Race))
    return result.scalars().all()


@router.get("/{race_id}", response_model=RaceResponse)
async def get_race(race_id: int, db: AsyncSession = Depends(db_session)):
    race = await db.get(Race, race_id)
    if not race:
        raise HTTPException(404, "Race not found")
    return race


@router.delete("/{race_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_race(race_id: int, db: AsyncSession = Depends(db_session)):
    race = await db.get(Race, race_id)
    if not race:
        raise HTTPException(404, "Race not found")

    await db.delete(race)
    await db.commit()
    return  {"message": "Race deleted"}