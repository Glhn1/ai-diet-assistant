from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
import json
import hashlib

from ..database import get_db
from ..services.diet_service import generate_diet_plan
from ..models.user_profile import UserProfile
from ..models.profile_db import MealPlan

router = APIRouter()


class DietRequest(BaseModel):
    user_id: int
    ingredients: list[str]
    profile: UserProfile
    force_new: bool = False


def normalize_ingredients(ingredients: list[str]) -> list[str]:
    return sorted([
        item.strip().lower()
        for item in ingredients
        if item and item.strip()
    ])


def profile_to_dict(profile: UserProfile) -> dict:
    if hasattr(profile, "model_dump"):
        return profile.model_dump()

    return profile.dict()


def create_input_hash(ingredients: list[str], profile: UserProfile) -> tuple[str, str, str]:
    normalized_ingredients = normalize_ingredients(ingredients)
    profile_dict = profile_to_dict(profile)

    payload = {
        "ingredients": normalized_ingredients,
        "profile": profile_dict
    }

    payload_text = json.dumps(
        payload,
        ensure_ascii=False,
        sort_keys=True
    )

    input_hash = hashlib.sha256(payload_text.encode("utf-8")).hexdigest()

    ingredients_snapshot = json.dumps(
        normalized_ingredients,
        ensure_ascii=False
    )

    profile_snapshot = json.dumps(
        profile_dict,
        ensure_ascii=False,
        sort_keys=True
    )

    return input_hash, ingredients_snapshot, profile_snapshot


@router.post("/diet-plan/")
def create_diet_plan(data: DietRequest, db: Session = Depends(get_db)):
    input_hash, ingredients_snapshot, profile_snapshot = create_input_hash(
        data.ingredients,
        data.profile
    )

    if not data.force_new:
        existing_plan = (
            db.query(MealPlan)
            .filter(
                MealPlan.user_id == data.user_id,
                MealPlan.input_hash == input_hash
            )
            .order_by(MealPlan.created_at.desc())
            .first()
        )

        if existing_plan:
            print("--> [BAŞARI] Aynı içerik için plan DB cache üzerinden getirildi.")
            return {
                "ingredients": data.ingredients,
                "profile": profile_to_dict(data.profile),
                "diet_plan": json.loads(existing_plan.plan_data),
                "created_at": existing_plan.created_at,
                "source": "cache"
            }

    try:
        plan = generate_diet_plan(
            ingredients=data.ingredients,
            profile=data.profile
        )

        new_db_plan = MealPlan(
            user_id=data.user_id,
            plan_data=json.dumps(plan, ensure_ascii=False),
            ingredients_snapshot=ingredients_snapshot,
            profile_snapshot=profile_snapshot,
            input_hash=input_hash
        )

        db.add(new_db_plan)
        db.commit()
        db.refresh(new_db_plan)

        return {
            "ingredients": data.ingredients,
            "profile": profile_to_dict(data.profile),
            "diet_plan": plan,
            "source": "gemini"
        }

    except Exception as e:
        db.rollback()
        print(f"--> Diyet planı oluşturma hatası: {e}")
        raise HTTPException(status_code=500, detail="Plan oluşturulamadı.")


@router.get("/diet-plans/history/{user_id}")
def get_diet_history(user_id: int, db: Session = Depends(get_db)):
    plans = (
        db.query(MealPlan)
        .filter(MealPlan.user_id == user_id)
        .order_by(MealPlan.created_at.desc())
        .all()
    )

    history = []

    for p in plans:
        history.append({
            "id": p.id,
            "created_at": p.created_at.strftime("%d.%m.%Y %H:%M") if p.created_at else "Bilinmeyen Tarih",
            "ingredients_snapshot": json.loads(p.ingredients_snapshot) if p.ingredients_snapshot else [],
            "profile_snapshot": json.loads(p.profile_snapshot) if p.profile_snapshot else {},
            "plan_data": json.loads(p.plan_data),
            "input_hash": p.input_hash
        })

    return history