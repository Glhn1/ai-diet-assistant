from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional, Any
from sqlalchemy.orm import Session
import json

from ..database import get_db
from ..services.shopping_service import generate_shopping_list
from ..models.profile_db import ShoppingListRecord

router = APIRouter()


class ShoppingRequest(BaseModel):
    user_id: int
    ingredients: List[str] = []
    diet_plan: Optional[Any] = None


@router.post("/shopping-list/")
def create_shopping_list(request: ShoppingRequest, db: Session = Depends(get_db)):
    shopping_list = generate_shopping_list(
        ingredients=request.ingredients,
        diet_plan=request.diet_plan
    )

    result = {
        "ingredients": request.ingredients,
        "shopping_list": shopping_list,
        "source": "weekly_plan_rule_based"
    }

    new_record = ShoppingListRecord(
        user_id=request.user_id,
        list_data=json.dumps(result, ensure_ascii=False),
        ingredients_snapshot=json.dumps(request.ingredients, ensure_ascii=False),
        diet_plan_snapshot=json.dumps(request.diet_plan, ensure_ascii=False)
    )

    db.add(new_record)
    db.commit()
    db.refresh(new_record)

    return result


@router.get("/shopping-list/history/{user_id}")
def get_shopping_list_history(user_id: int, db: Session = Depends(get_db)):
    records = (
        db.query(ShoppingListRecord)
        .filter(ShoppingListRecord.user_id == user_id)
        .order_by(ShoppingListRecord.created_at.desc())
        .all()
    )

    history = []

    for record in records:
        history.append({
            "id": record.id,
            "created_at": record.created_at.strftime("%d.%m.%Y %H:%M") if record.created_at else "Bilinmeyen Tarih",
            "list_data": json.loads(record.list_data) if record.list_data else None,
            "ingredients_snapshot": json.loads(record.ingredients_snapshot) if record.ingredients_snapshot else [],
            "diet_plan_snapshot": json.loads(record.diet_plan_snapshot) if record.diet_plan_snapshot else None
        })

    return history