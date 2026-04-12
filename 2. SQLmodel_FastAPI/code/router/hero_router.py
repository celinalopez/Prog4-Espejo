from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session

from database import get_session
from schemas.hero import HeroCreate, HeroResponse, HeroUpdate
from services.hero_service import create_hero, get_hero_by_id, list_heroes, update_hero, delete_hero

router = APIRouter(prefix="/heroes", tags=["heroes"])

@router.post("/", response_model=HeroResponse)
def create(hero: HeroCreate, session: Session = Depends(get_session)):
    # El endpoint solo delega
    return create_hero(session, hero)


@router.get("/{hero_id}", response_model=HeroResponse)
def get_by_id(hero_id: int, session: Session = Depends(get_session)):
    try:
        return get_hero_by_id(session, hero_id)
    except ValueError as e:
        # El endpoint traduce el error lógico a HTTP
        raise HTTPException(status_code=404, detail=str(e))



@router.get("/", response_model= list[HeroResponse])
def list_all(session: Session = Depends(get_session)):
    return list_heroes(session)


@router.patch("/{hero_id}", response_model= HeroResponse)
def update(hero_id: int, hero: HeroUpdate,session: Session = Depends(get_session)):
    try:
        return update_hero(session, hero_id, hero)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))



@router.delete("/{hero_id}", status_code=204)
def delete(hero_id: int, session: Session = Depends(get_session)):
    try:
        delete_hero(session, hero_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))