import json
import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None


def get_profile_value(profile, field_name, default="Belirtilmedi"):
    if profile is None:
        return default

    if isinstance(profile, dict):
        value = profile.get(field_name, default)
    else:
        value = getattr(profile, field_name, default)

    if value is None or value == "":
        return default

    return value


def normalize_ingredients(ingredients):
    if not ingredients:
        return ["yumurta", "yoğurt", "salata malzemeleri"]

    if isinstance(ingredients, list):
        cleaned = [str(item).strip() for item in ingredients if str(item).strip()]
        return cleaned if cleaned else ["yumurta", "yoğurt", "salata malzemeleri"]

    if isinstance(ingredients, str):
        cleaned = [item.strip() for item in ingredients.split(",") if item.strip()]
        return cleaned if cleaned else ["yumurta", "yoğurt", "salata malzemeleri"]

    return ["yumurta", "yoğurt", "salata malzemeleri"]


def normalize_allergies(allergies):
    if allergies is None:
        return "Belirtilmedi"

    if isinstance(allergies, list):
        cleaned = [str(item).strip() for item in allergies if str(item).strip()]
        return ", ".join(cleaned) if cleaned else "Belirtilmedi"

    if isinstance(allergies, str):
        return allergies.strip() if allergies.strip() else "Belirtilmedi"

    return str(allergies)


def clean_gemini_json(text):
    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "", 1).strip()

    if text.startswith("```"):
        text = text.replace("```", "", 1).strip()

    if text.endswith("```"):
        text = text[:-3].strip()

    first_brace = text.find("{")
    last_brace = text.rfind("}")

    if first_brace != -1 and last_brace != -1:
        text = text[first_brace:last_brace + 1]

    return text.strip()


def fallback_diet_plan(ingredients, profile):
    goal = get_profile_value(profile, "goal", "Sağlıklı beslenmek")
    diet_type = get_profile_value(profile, "diet_type", "Normal")
    allergies = normalize_allergies(
        get_profile_value(profile, "allergies", "Belirtilmedi")
    )

    safe_ingredients = normalize_ingredients(ingredients)
    first_ingredient = safe_ingredients[0] if safe_ingredients else "yumurta"

    base_note = (
        "Bu plan Gemini API kota, yoğunluk veya bağlantı hatası durumunda "
        "oluşturulan güvenli fallback plandır. "
        f"Kullanıcı hedefi: {goal}, diyet tipi: {diet_type}, alerjiler: {allergies}. "
        "Bu plan bilgilendirme amaçlıdır, tıbbi tavsiye değildir."
    )

    return {
        "week_plan": [
            {
                "day": "Pazartesi",
                "breakfast": f"{first_ingredient} ile hafif kahvaltı tabağı",
                "lunch": "Yoğurtlu sebze salatası ve tam buğday ekmeği",
                "dinner": "Izgara tavuk veya sebze sote"
            },
            {
                "day": "Salı",
                "breakfast": "Yulaf, yoğurt ve meyve",
                "lunch": "Mercimek çorbası ve salata",
                "dinner": "Sebzeli omlet veya proteinli sebze tabağı"
            },
            {
                "day": "Çarşamba",
                "breakfast": "Peynir, yumurta ve yeşillik tabağı",
                "lunch": "Bulgur pilavı ve yoğurt",
                "dinner": "Sebzeli tavuk sote"
            },
            {
                "day": "Perşembe",
                "breakfast": "Tam buğday ekmeği ile sağlıklı tost",
                "lunch": "Nohutlu salata",
                "dinner": "Fırında sebze ve protein kaynağı"
            },
            {
                "day": "Cuma",
                "breakfast": "Yulaf ezmesi ve meyve",
                "lunch": "Ton balıklı veya baklagilli salata",
                "dinner": "Sebzeli makarna veya bulgur"
            },
            {
                "day": "Cumartesi",
                "breakfast": "Sebzeli omlet",
                "lunch": "Yoğurtlu tavuk salatası",
                "dinner": "Izgara köfte veya sebze yemeği"
            },
            {
                "day": "Pazar",
                "breakfast": "Kahvaltı tabağı: peynir, yumurta, yeşillik",
                "lunch": "Sebze çorbası ve salata",
                "dinner": "Hafif sebze yemeği ve yoğurt"
            }
        ],
        "summary": base_note,
        "source": "fallback"
    }


def generate_diet_plan(ingredients, profile):
    try:
        if client is None:
            raise Exception("GEMINI_API_KEY bulunamadı.")

        ingredient_list = normalize_ingredients(ingredients)
        ingredient_text = ", ".join(ingredient_list)

        age = get_profile_value(profile, "age")
        weight = get_profile_value(profile, "weight")
        height = get_profile_value(profile, "height")
        goal = get_profile_value(profile, "goal")
        diet_type = get_profile_value(profile, "diet_type")
        allergies = normalize_allergies(
            get_profile_value(profile, "allergies", "Belirtilmedi")
        )
        bmi = get_profile_value(profile, "bmi")
        bmi_status = get_profile_value(profile, "bmi_status")

        prompt = f"""
Sen profesyonel bir diyetisyen ve haftalık beslenme planı asistanısın.

Kullanıcının mevcut malzemeleri:
{ingredient_text}

Kullanıcı profili:
- Yaş: {age}
- Kilo: {weight}
- Boy: {height}
- Hedef: {goal}
- Diyet tipi: {diet_type}
- Alerjiler: {allergies}
- BMI: {bmi}
- BMI durumu: {bmi_status}

Görevin:
Kullanıcının mevcut malzemelerini, hedefini, diyet tipini ve alerjilerini dikkate alarak 7 günlük sağlıklı bir beslenme planı oluştur.

Kurallar:
- Cevap sadece JSON formatında olsun.
- Markdown kullanma.
- Açıklama metni ekleme.
- Kullanıcının alerjisi olan malzemeleri kullanma.
- Diyet tipine aykırı yiyecek önerme.
- Her gün kahvaltı, öğle yemeği ve akşam yemeği olsun.
- Tarifler kısa ve uygulanabilir olsun.
- Türkçe yaz.
- Beslenme önerilerinin tıbbi tavsiye olmadığını summary alanında belirt.

JSON formatı tam olarak şöyle olsun:

{{
  "week_plan": [
    {{
      "day": "Pazartesi",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }},
    {{
      "day": "Salı",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }},
    {{
      "day": "Çarşamba",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }},
    {{
      "day": "Perşembe",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }},
    {{
      "day": "Cuma",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }},
    {{
      "day": "Cumartesi",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }},
    {{
      "day": "Pazar",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }}
  ],
  "summary": "Kısa genel değerlendirme",
  "source": "gemini"
}}
"""

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        text = response.text
        clean_text = clean_gemini_json(text)

        plan = json.loads(clean_text)

        if "week_plan" not in plan:
            raise Exception("Gemini çıktısında week_plan alanı yok.")

        if "source" not in plan:
            plan["source"] = "gemini"

        return plan

    except Exception as e:
        print("Diyet planı Gemini hatası, fallback plan kullanılacak:", e)
        return fallback_diet_plan(ingredients, profile)