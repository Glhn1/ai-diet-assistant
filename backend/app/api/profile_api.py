from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from ..database import get_db
from ..models.profile_db import Profile

router = APIRouter()

class ProfileRequest(BaseModel):

    user_id: int
    age: int
    weight: int
    height: int
    goal: str
    diet_type: str
    allergies: str

# BMI Durumunu Hesaplayan Yardımcı Fonksiyon

def calculate_bmi_details(weight: int, height: int):

    if not height or not weight:

        return 0.0, "Hesaplanmadı"

    # BMI = Kilo / (Boy(m)^2)

    bmi_value = round(weight / ((height / 100) ** 2), 1)

    # Durum Belirleme

    if bmi_value < 18.5:
        status = "Düşük (Zayıf) ⚠️"
    elif 18.5 <= bmi_value < 25.0:
        status = "İdeal (Normal) ✅"
    elif 25.0 <= bmi_value < 30.0:
        status = "Yüksek (Fazla Kilolu) ⚠️"
    else:
        status = "Çok Yüksek (Obez) 🚨"

    return bmi_value, status
# 1. Profil Getirme

@router.get("/get-profile/{user_id}")

def get_profile(user_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.user_id == user_id).first()
    if not profile:

        raise HTTPException(status_code=404, detail="Profil bulunamadı")
    
    return {
    "age": profile.age,
    "weight": profile.weight,
    "height": profile.height,
    "goal": profile.goal,
    "diet_type": profile.diet_type,
    "allergies": profile.allergies,
    "bmi": profile.bmi,
    "bmi_status": profile.bmi_status,
    "current_calories": profile.current_calories or 0,
    "current_water": profile.current_water or 0.0
}

# 2. Profil Kaydetme ve Güncelleme (Her güncellemede BMI yeniden hesaplanır ve kaydedilir)
@router.post("/save-profile/")
async def save_profile(data: ProfileRequest, db: Session = Depends(get_db)):
    existing_profile = db.query(Profile).filter(Profile.user_id == data.user_id).first()

    # Yeni BMI ve Durum hesaplaması yapılıyor
    bmi_val, bmi_stat = calculate_bmi_details(data.weight, data.height)

    if existing_profile:
        # Varsa: Mevcut profili ve BMI verilerini tamamen güncelle
        existing_profile.age = data.age
        existing_profile.weight = data.weight
        existing_profile.height = data.height
        existing_profile.goal = data.goal
        existing_profile.diet_type = data.diet_type
        existing_profile.allergies = data.allergies
        existing_profile.bmi = bmi_val
        existing_profile.bmi_status = bmi_stat
    else:

        # Yoksa: İlk defa oluştur ve kaydet
        new_profile = Profile(
            user_id=data.user_id,
            age=data.age,
            weight=data.weight,
            height=data.height,
            goal=data.goal,
            diet_type=data.diet_type,
            allergies=data.allergies,
            bmi=bmi_val,
            bmi_status=bmi_stat
        )
        db.add(new_profile)

    db.commit()
    return {
        "message": "Profil ve BMI başarıyla kaydedildi",
        "bmi": bmi_val,
        "bmi_status": bmi_stat
    }

# app/api/profile_api.py dosyasının en altına ekleyin:
from ..models.profile_db import SavedRecipe

@router.get("/get-recipes/{user_id}")

def get_user_saved_recipes(user_id: int, db: Session = Depends(get_db)):
    recipes = db.query(SavedRecipe).filter(SavedRecipe.user_id == user_id).order_by(SavedRecipe.id.desc()).all()
    return recipes 

