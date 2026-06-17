import unicodedata
import os
import mimetypes
from dotenv import load_dotenv
from google import genai
from google.genai import types
load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def analyze_image(image_path: str):
    try:
        mime_type, _ = mimetypes.guess_type(image_path)
        if mime_type is None:
            mime_type = "image/jpeg"
        with open(image_path, "rb") as image_file:
            image_bytes = image_file.read()

        prompt = """
Bu görseldeki yenilebilir malzemeleri tespit et.

Kurallar:
- Sadece yiyecek/içecek/malzeme isimlerini yaz.
- Türkçe yaz.
- Açıklama yazma.
- Cümle kurma.
- Sadece virgülle ayrılmış liste ver.
- Emin olmadığın nesneleri yazma.

Örnek çıktı:
domates, yumurta, beyaz peynir, yeşil biber
"""
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=image_bytes,
                    mime_type=mime_type
                )
            ]
        )
        text = response.text.strip().lower()
        ingredients = [
            item.strip(" -•\n\t")
            for item in text.replace("\n", ",").split(",")
            if item.strip()
        ]
        if not ingredients:
            return ["malzeme tespit edilemedi"]
        return ingredients
    except Exception as e:
        print("Görsel analiz hatası:", e)
        return ["görsel analiz hatası"]

def normalize_text(value: str) -> str:
    if not value:
        return ""

    value = value.lower().strip()
    value = unicodedata.normalize("NFKD", value)
    value = "".join([c for c in value if not unicodedata.combining(c)])
    return value


def parse_allergies(profile) -> list[str]:
    if not profile:
        return []

    allergies = getattr(profile, "allergies", "")

    if not allergies:
        return []

    if isinstance(allergies, list):
        return [normalize_text(item) for item in allergies if item]

    return [
        normalize_text(item)
        for item in str(allergies).split(",")
        if item.strip()
    ]


def split_safe_and_blocked_ingredients(ingredients: list[str], profile):
    allergy_list = parse_allergies(profile)

    safe_ingredients = []
    blocked_ingredients = []

    for ingredient in ingredients:
        normalized_ingredient = normalize_text(ingredient)

        is_blocked = any(
            allergy in normalized_ingredient or normalized_ingredient in allergy
            for allergy in allergy_list
        )

        if is_blocked:
            blocked_ingredients.append(ingredient)
        else:
            safe_ingredients.append(ingredient)

    return safe_ingredients, blocked_ingredients

def format_profile_for_prompt(profile):
    if not profile:
        return """
Kullanıcı profili bulunamadı.
Bu nedenle tarif genel sağlıklı beslenme ilkelerine göre hazırlanmalıdır.
"""

    allergies = getattr(profile, "allergies", None)
    if not allergies:
        allergies = "Belirtilmedi"

    return f"""
Kullanıcı profili:
- Yaş: {getattr(profile, "age", "Belirtilmedi")}
- Kilo: {getattr(profile, "weight", "Belirtilmedi")} kg
- Boy: {getattr(profile, "height", "Belirtilmedi")} cm
- Hedef: {getattr(profile, "goal", "Belirtilmedi")}
- Diyet tipi: {getattr(profile, "diet_type", "Belirtilmedi")}
- Alerjiler: {allergies}
- BMI: {getattr(profile, "bmi", "Hesaplanmadı")}
- BMI durumu: {getattr(profile, "bmi_status", "Hesaplanmadı")}
"""


def generate_recipe(ingredients: list, profile=None):
    profile_text = format_profile_for_prompt(profile)
    safe_ingredients, blocked_ingredients = split_safe_and_blocked_ingredients(ingredients, profile)

    if not safe_ingredients:
        safe_ingredients = []

    prompt = f"""
Sen bir diyetisyen, beslenme danışmanı ve profesyonel yemek asistanısın.

Kullanıcının buzdolabında tespit edilen tüm malzemeler:
{", ".join(ingredients)}

Alerji/diyet kısıtına göre kullanılabilir malzemeler:
{", ".join(safe_ingredients) if safe_ingredients else "Uygun malzeme bulunamadı"}

Alerji nedeniyle kullanılmaması gereken tespit edilen malzemeler:
{", ".join(blocked_ingredients) if blocked_ingredients else "Yok"}

{profile_text}

Görevin:
Kullanıcının elindeki malzemeleri, sağlık hedefini, diyet tipini ve alerjilerini dikkate alarak sağlıklı, uygulanabilir, dengeli ve gerçekçi bir yemek tarifi önermek.

Çok önemli kurallar:
- Cevabı tamamen Türkçe ver.
- Kullanıcının alerjisi olan hiçbir malzemeyi önerme.
- Kullanıcının diyet tipine aykırı malzeme kullanma.
- Kullanıcının hedefini dikkate al:
  - Kilo vermek istiyorsa daha hafif ve dengeli tarif öner.
  - Kilo almak veya kas kazanmak istiyorsa protein ve enerji açısından daha güçlü tarif öner.
  - Sağlıklı beslenmek istiyorsa dengeli bir öğün öner.
- Kullanıcının elindeki malzemeleri öncelikli kullan.
- Gerekirse temel mutfak malzemeleri ekleyebilirsin: tuz, karabiber, zeytinyağı, su, baharat.
- Pişirme yöntemi mantıklı olsun: ocak, fırın, tost makinesi, blender veya airfryer kullanılabilir.
- Mikrodalga kullanma.
- Tarif gerçek hayatta yapılabilir olsun.
- Uydurma veya anlamsız yemek adı kullanma.
- Malzeme miktarlarını yaklaşık belirt: 2 adet, biraz, bir miktar gibi.
- Besin değerleri yaklaşık tahmin olarak verilecek; kesin laboratuvar sonucu gibi sunma.
- Diyet notu abartılı veya kesin bilimsel iddia içermesin.
- Eğer malzemeler yetersizse bunu belirt ve eksik olan 1-2 temel malzemeyi öner.
- Alerji veya diyet kısıtı nedeniyle bazı malzemeler uygun değilse bunu kibarca belirt.

Cevap formatı tam olarak şöyle olsun:

Tarif Adı:
...

Öğün Türü:
...

Kişiselleştirme Nedeni:
...

Neden Bu Tarif Uygun:
...

Kullanılan Malzemeler:
- ...

Eklenebilecek Temel Malzemeler:
- ...

Hazırlanışı:
1. ...
2. ...
3. ...

Yaklaşık Besin Değeri:
- Tahmini kalori: ...
- Tahmini protein: ...
- Tahmini karbonhidrat: ...
- Tahmini yağ: ...

Diyet Notu:
...
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        result = response.text.strip()
        return result
    except Exception as e:
        print("Tarif üretme hatası:", e)
        return fallback_recipe(ingredients, profile)


def fallback_recipe(ingredients: list, profile=None):
    safe_ingredients, blocked_ingredients = split_safe_and_blocked_ingredients(ingredients, profile)

    if profile:
        goal = getattr(profile, "goal", "sağlıklı beslenme")
        diet_type = getattr(profile, "diet_type", "normal")
        allergies = getattr(profile, "allergies", "Belirtilmedi")
    else:
        goal = "sağlıklı beslenme"
        diet_type = "normal"
        allergies = "Belirtilmedi"

    if not safe_ingredients:
        safe_ingredients = ["uygun temel malzeme tespit edilemedi"]

    ingredients_text = "\n".join([f"- {item}" for item in safe_ingredients])

    blocked_text = (
        "\n".join([f"- {item}" for item in blocked_ingredients])
        if blocked_ingredients
        else "- Yok"
    )

    return f"""

Tarif Adı:
Alerjiye Uygun Pratik Sağlıklı Tarif

Öğün Türü:
Kahvaltı / Öğle / Akşam

Kişiselleştirme Nedeni:
Bu tarif, kullanıcının hedefi olan "{goal}" ve diyet tercihi olan "{diet_type}" dikkate alınarak hazırlanmıştır.
Alerji bilgisi: {allergies}

Alerji Nedeniyle Kullanılmayan Malzemeler:
{blocked_text}

Neden Bu Tarif Uygun:
Bu tarif, kullanıcının alerji bilgileri dikkate alınarak güvenli malzemelerle oluşturulmuştur.
Alerji olarak belirtilen malzemeler tariften çıkarılmıştır.
Gemini API kotası veya bağlantı sorunu oluştuğunda sistemin çalışmaya devam etmesi için güvenli fallback tarif mekanizması kullanılmıştır.

Kullanılan Malzemeler:
{ingredients_text}

Eklenebilecek Temel Malzemeler:
- Tuz
- Karabiber
- Zeytinyağı

Hazırlanışı:
1. Kullanılabilir malzemeleri temizleyip uygun şekilde doğrayın.
2. Alerji olarak belirtilen malzemeleri kesinlikle kullanmayın.
3. Uygun bir tavaya az miktarda zeytinyağı ekleyip ısıtın.
4. Güvenli malzemeleri birkaç dakika kontrollü şekilde pişirin.
5. Sıcak servis edin.

Yaklaşık Besin Değeri:
- Tahmini kalori: 300-500 kcal
- Tahmini protein: 15-30 g
- Tahmini karbonhidrat: 20-45 g
- Tahmini yağ: 10-25 g

Diyet Notu:
Bu değerler yaklaşık tahmindir. Kullanıcının ciddi bir alerjisi veya özel sağlık durumu varsa bir uzman görüşü alınmalıdır.
"""
