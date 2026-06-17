from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..database import get_db
from ..models.profile_db import Profile

router = APIRouter()


class CaloriesRequest(BaseModel):
    user_id: int
    calories: int


class WaterRequest(BaseModel):
    user_id: int
    water: float


@router.post("/update-calories/")
def update_calories(data: CaloriesRequest, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == data.user_id).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profil bulunamadı")

    if data.calories == 0:
        profile.current_calories = 0
    else:
        profile.current_calories = (profile.current_calories or 0) + data.calories

    db.commit()
    db.refresh(profile)

    return {
        "message": "Kalori bilgisi güncellendi",
        "current_calories": profile.current_calories
    }


@router.post("/update-water/")
def update_water(data: WaterRequest, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == data.user_id).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profil bulunamadı")

    if data.water == 0:
        profile.current_water = 0.0
    else:
        profile.current_water = round((profile.current_water or 0.0) + data.water, 2)

    db.commit()
    db.refresh(profile)

    return {
        "message": "Su bilgisi güncellendi",
        "current_water": profile.current_water
    }