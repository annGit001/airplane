from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from aviation.schemas import AirplaneResponse, AirplaneCreate, AirplaneUpdate
from conf import db_session
from conf import db_session
from models import Airplane, Place
router = APIRouter(prefix="/api/v1/aviation", tags=["aviation"])


@router.post("/", response_model = AirplaneResponse, status_code=status.HTTP_201_CREATED)
async def create_airplane(payload:AirplaneCreate, db:AsyncSession = Depends(db_session)):
    airplane_data = payload.model_dump(exclude={"places"})
    db_airplane = Airplane(**airplane_data)

    for place_data in payload.places:
        db_place = Place(**place_data.model_dump())
        db_airplane.places.append(db_place)

    db.add(db_airplane)
    await db.commit()
    await db.refresh(db_airplane)

    stmt = (
        select(Airplane)
        .options(selectinload(Airplane.places))
        .where(Airplane.id == db_airplane.id)
    )
    result = await db.scalar(stmt)

    return result

@router.get("/", response_model=list[AirplaneResponse])
async def read_airplanes(db: AsyncSession = Depends(db_session)):
    stmt = select(Airplane).options(selectinload(Airplane.places))
    result = await db.execute(stmt)
    airplanes = result.scalars().all()
    return airplanes


@router.get("/{airplane_id}", response_model=AirplaneResponse)
async def read_airplane(airplane_id: int, db: AsyncSession = Depends(db_session)):
    db_airplane = await db.get(
        Airplane,
        airplane_id,
        options=[selectinload(Airplane.places)]
    )
    if not db_airplane:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Airplane with id {airplane_id} not found"
        )
    return db_airplane


@router.patch("/{airplane_id}", response_model=AirplaneResponse)
async def update_airplane(airplane_id: int, payload: AirplaneUpdate, db: AsyncSession = Depends(db_session)):
    db_airplane = await db.get(Airplane, airplane_id, options=[selectinload(Airplane.places)])
    if not db_airplane:
        raise HTTPException(status_code=404, detail="Airplane not found")

    update_data = payload.model_dump(exclude_unset=True, exclude={"places"})
    for key, value in update_data.items():
        setattr(db_airplane, key, value)
    if payload.places is not None:
        db_airplane.places.clear()
        for place_data in payload.places:
            db_place = Place(**place_data.model_dump())
            db_airplane.places.append(db_place)

    await db.commit()
    await db.refresh(db_airplane)
    return db_airplane


@router.delete("/{airplane_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_airplane(airplane_id: int, db: AsyncSession = Depends(db_session)):
    db_airplane = await db.get(Airplane, airplane_id)
    if not db_airplane:
        raise HTTPException(status_code=404, detail="Airplane not found")

    await db.delete(db_airplane)
    await db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
