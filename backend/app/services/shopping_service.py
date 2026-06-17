import re
import unicodedata
from typing import Any


PANTRY_ITEMS = {
    "su",
    "tuz",
    "karabiber",
    "pul biber",
    "kekik",
    "nane",
    "kimyon",
    "baharat",
    "zeytinyağı"
}


COMMON_FOOD_ITEMS = [
    "yumurta",
    "peynir",
    "beyaz peynir",
    "kaşar",
    "lor peyniri",
    "yoğurt",
    "süt",
    "ayran",

    "tavuk",
    "tavuk göğsü",
    "et",
    "kırmızı et",
    "kıyma",
    "balık",
    "somon",
    "ton balığı",

    "domates",
    "salatalık",
    "biber",
    "yeşil biber",
    "kırmızı biber",
    "soğan",
    "sarımsak",
    "patates",
    "havuç",
    "brokoli",
    "kabak",
    "patlıcan",
    "ıspanak",
    "marul",
    "roka",
    "maydanoz",
    "dereotu",
    "mantar",
    "avokado",

    "pirinç",
    "bulgur",
    "makarna",
    "tam buğday ekmeği",
    "ekmek",
    "yulaf",
    "yulaf ezmesi",
    "kinoa",

    "mercimek",
    "nohut",
    "kuru fasulye",
    "barbunya",
    "bezelye",

    "elma",
    "muz",
    "portakal",
    "mandalina",
    "çilek",
    "üzüm",
    "limon",

    "ceviz",
    "badem",
    "fındık",
    "chia tohumu",
    "keten tohumu",

    "salata malzemeleri"
]


def normalize_text(value: str) -> str:
    if not value:
        return ""

    value = value.lower().strip()
    value = unicodedata.normalize("NFKD", value)
    value = "".join([c for c in value if not unicodedata.combining(c)])
    return value


def extract_text_from_diet_plan(data: Any) -> str:
    """
    Diet plan dict/list/string olabilir.
    Bu fonksiyon tüm içeriği tek metne çevirir.
    """
    if data is None:
        return ""

    if isinstance(data, dict):
        parts = []
        for value in data.values():
            parts.append(extract_text_from_diet_plan(value))
        return " ".join(parts)

    if isinstance(data, list):
        return " ".join(extract_text_from_diet_plan(item) for item in data)

    return str(data)


def contains_food(text: str, food: str) -> bool:
    """
    'et' kelimesi 'diyet' içinde geçiyor diye yanlış eşleşmesin diye
    kelime sınırı benzeri kontrol yapıyoruz.
    """
    letters = "a-zçğıöşü"
    pattern = rf"(?<![{letters}]){re.escape(food)}(?![{letters}])"
    return re.search(pattern, text) is not None


def extract_foods_from_plan(diet_plan: Any) -> list[str]:
    plan_text = normalize_text(extract_text_from_diet_plan(diet_plan))

    found_items = []

    for food in COMMON_FOOD_ITEMS:
        normalized_food = normalize_text(food)

        if contains_food(plan_text, normalized_food):
            found_items.append(food)

    return sorted(set(found_items))


def is_already_available(food: str, available_ingredients: list[str]) -> bool:
    normalized_food = normalize_text(food)

    for ingredient in available_ingredients:
        normalized_ingredient = normalize_text(ingredient)

        if normalized_food in normalized_ingredient or normalized_ingredient in normalized_food:
            return True

    return False


def generate_shopping_list(ingredients: list[str], diet_plan=None):
    """
    Haftalık diyet planına ve kullanıcının mevcut malzemelerine göre
    alışveriş listesi oluşturur.
    """

    available_ingredients = [
        item.strip()
        for item in ingredients
        if item and item.strip()
    ]

    plan_items = extract_foods_from_plan(diet_plan)

    shopping_list = []

    # Evde olan malzemeler
    for item in available_ingredients:
        shopping_list.append({
            "item": item,
            "status": "evde var",
            "category": "Mevcut malzemeler"
        })

    # Eğer diyet planından malzeme çıkarılamazsa temel öneriler ekle
    if not plan_items:
        plan_items = [
            "yoğurt",
            "yumurta",
            "tam buğday ekmeği",
            "salata malzemeleri",
            "tavuk göğsü",
            "yulaf ezmesi"
        ]

    # Eksik olan plan malzemeleri
    for item in plan_items:
        normalized_item = normalize_text(item)

        if normalized_item in PANTRY_ITEMS:
            continue

        if is_already_available(item, available_ingredients):
            continue

        shopping_list.append({
            "item": item,
            "status": "alınabilir",
            "category": "Haftalık plan için gerekli"
        })

    # Liste boş kalmasın
    if not shopping_list:
        shopping_list.append({
            "item": "Bu plan için ek alışveriş gerekmiyor",
            "status": "bilgi",
            "category": "Bilgi"
        })

    return shopping_list