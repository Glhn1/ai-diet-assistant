import json
from google import genai
from dotenv import load_dotenv
import os

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def fallback_diet_plan(ingredients, profile):
    goal = getattr(profile, "goal", "Sağlıklı beslenmek")
    diet_type = getattr(profile, "diet_type", "Normal")
    allergies = getattr(profile, "allergies", [])

    if isinstance(allergies, list):
        allergies_text = ", ".join(allergies) if allergies else "Belirtilmedi"
    else:
        allergies_text = str(allergies) if allergies else "Belirtilmedi"

    safe_ingredients = ingredients if ingredients else ["yumurta", "yoğurt", "salata malzemeleri"]

    base_note = (
        f"Bu plan Gemini API kota/yoğunluk hatası durumunda oluşturulan güvenli fallback plandır. "
        f"Kullanıcı hedefi: {goal}, diyet tipi: {diet_type}, alerjiler: {allergies_text}."
    )

    return {
        "week_plan": [
            {
                "day": "Pazartesi",
                "breakfast": f"{safe_ingredients[0]} ile hafif kahvaltı tabağı",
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


def clean_gemini_json(text):
    text = text.strip()

    if text.startswith("```json"):
        text = text.replace("```json", "", 1)

    if text.startswith("```"):
        text = text.replace("```", "", 1)

    if text.endswith("```"):
        text = text[:-3]

    return text.strip()


def generate_diet_plan(ingredients, profile):
    prompt = f"""
Sen profesyonel bir diyetisyen ve haftalık beslenme planı asistanısın.

Kullanıcının mevcut malzemeleri:
{ingredients}

Kullanıcı profili:
- Yaş: {profile.age}
- Kilo: {profile.weight}
- Boy: {profile.height}
- Hedef: {profile.goal}
- Diyet tipi: {profile.diet_type}
- Alerjiler: {profile.allergies}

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

JSON formatı tam olarak şöyle olsun:

{
  "week_plan": [
    {
      "day": "Pazartesi",
      "breakfast": "...",
      "lunch": "...",
      "dinner": "..."
    }
  ],
  "summary": "Kısa genel değerlendirme",
  "source": "gemini"
}
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )

        text = response.text
        clean_text = clean_gemini_json(text)

        plan = json.loads(clean_text)

        if "source" not in plan:
            plan["source"] = "gemini"

        return plan

    except Exception as e:
        print("Diyet planı Gemini hatası, fallback plan kullanılacak:", e)
        return fallback_diet_plan(ingredients, profile)