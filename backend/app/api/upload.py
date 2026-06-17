import os
import tempfile

from pathlib import Path
from fastapi import APIRouter, File, UploadFile, Depends, Form, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from ..services.ai_service import analyze_image, generate_recipe
from ..services.nutrition_service import calculate_nutrition
from ..models.profile_db import SavedRecipe, Profile

router = APIRouter()

ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp"
}

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB


def extract_recipe_title(recipe: str, ingredients: list[str]) -> str:
    dynamic_title = "Yapay Zeka Özel Tarifi"

    if recipe:
        lines = [
            line.strip().replace("*", "").replace("#", "")
            for line in recipe.split("\n")
            if line.strip()
        ]

        for line in lines:
            clean_line = line

            prefixes_to_remove = [
                "Tarif Adı:",
                "Tarif Adı",
                "Tarif:",
                "Başlık:",
                "Yemek Adı:"
            ]

            for prefix in prefixes_to_remove:
                if clean_line.lower().startswith(prefix.lower()):
                    clean_line = clean_line[len(prefix):].strip()

            if not clean_line:
                continue

            lower_line = clean_line.lower()

            if not lower_line.startswith((
                "merhaba",
                "işte",
                "harika",
                "bugün",
                "afiyet",
                "malzemeler",
                "yapılışı",
                "hazırlanışı",
                "öğün türü",
                "neden bu tarif"
            )):
                dynamic_title = clean_line[:45] + "..." if len(clean_line) > 45 else clean_line
                break

    if dynamic_title == "Yapay Zeka Özel Tarifi" and isinstance(ingredients, list) and len(ingredients) >= 2:
        dynamic_title = f"{ingredients[0].title()} ve {ingredients[1].title()} Tarifi"

    return dynamic_title


@router.post("/upload/")
async def upload_image(
    file: UploadFile = File(...),
    user_id: int = Form(...),
    db: Session = Depends(get_db)
):
    temp_file_path = None

    try:
        if file.content_type not in ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Sadece JPG, PNG veya WEBP formatında görsel yükleyebilirsiniz."
            )

        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Boş dosya yüklenemez."
            )

        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail="Dosya boyutu en fazla 5 MB olabilir."
            )

        suffix = ALLOWED_IMAGE_TYPES[file.content_type]

        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_file:
            temp_file.write(file_bytes)
            temp_file_path = temp_file.name

        ingredients = analyze_image(temp_file_path)
        
        if (
            not ingredients
            or "görsel analiz hatası" in ingredients
            or "malzeme tespit edilemedi" in ingredients
        ):
            print("--> Görsel analiz başarısız oldu. Demo fallback malzemeleri kullanılacak.")
            ingredients = ["yumurta", "domates", "yeşil biber", "peynir"]

        user_profile = db.query(Profile).filter(Profile.user_id == user_id).first()
        recipe = generate_recipe(ingredients, user_profile)
        nutrition = calculate_nutrition(ingredients)

        title = extract_recipe_title(recipe, ingredients)

        kcal = nutrition.get("calories", "300-500 kcal") if isinstance(nutrition, dict) else "300-500 kcal"
        tag = "Öğle veya Akşam Yemeği"
        ingredients_str = ", ".join(ingredients) if isinstance(ingredients, list) else str(ingredients)

        new_recipe = SavedRecipe(
            user_id=user_id,
            title=title,
            kcal=kcal,
            tag=tag,
            ingredients=ingredients_str,
            recipe_text=recipe
        )

        db.add(new_recipe)
        db.commit()
        db.refresh(new_recipe)

        return {
            "id": new_recipe.id,
            "title": title,
            "ingredients": ingredients,
            "recipe": recipe,
            "nutrition": nutrition,
            "saved_recipe": {
                "id": new_recipe.id,
                "title": title,
                "kcal": kcal,
                "tag": tag,
                "ingredients": ingredients_str,
                "recipe_text": recipe
            }
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        print("Upload işlemi sırasında hata:", e)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Görsel işlenirken beklenmeyen bir hata oluştu."
        )

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception as e:
                print("Geçici dosya silinemedi:", e)