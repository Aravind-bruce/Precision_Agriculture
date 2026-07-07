import pickle
import numpy as np
import requests
from django.shortcuts import render
from groq import Groq
from.models import CropRecommendation

# =========================
# LOAD MODEL
# =========================
model = pickle.load(open("model/crop_model.pkl", "rb"))

# =========================
# GROQ CLIENT
# =========================
client = Groq(api_key="GROQ_API_KEY")

# =========================
# SOIL MAPPING
# =========================
soil_map = {
    "Red": [60, 40, 40, 6.5],
    "Black": [80, 50, 50, 7.0],
    "Sandy": [40, 30, 30, 5.5],
    "Clay": [70, 45, 45, 6.8]
}

# =========================
# RAINFALL
# =========================
rainfall_map = {
    "Low": 50,
    "Medium": 150,
    "High": 300
}

# =========================
# DISTRICT COORDS
# =========================
district_coords = {
    "Coimbatore": (11.0168, 76.9558),
    "Chennai": (13.0827, 80.2707),
    "Madurai": (9.9252, 78.1198),
    "Salem": (11.6643, 78.1460),
    "Erode": (11.3410, 77.7172),
    "Tiruppur": (11.1085, 77.3411),
    "Trichy": (10.7905, 78.7047),
    "Vellore": (12.9165, 79.1325),
    "Thoothukudi": (8.7642, 78.1348),
    "Dindigul": (10.3624, 77.9695),
    "Karur": (10.9601, 78.0766),
    "Namakkal": (11.2194, 78.1674),
    "Thanjavur": (10.7867, 79.1378),
    "Nagapattinam": (10.7650, 79.8431),
    "Cuddalore": (11.7480, 79.7714),
    "Villupuram": (11.9390, 79.4920),
    "Kanchipuram": (12.8342, 79.7036),
    "Tiruvallur": (13.1439, 79.9084),
    "Krishnagiri": (12.5186, 78.2137),
    "Dharmapuri": (12.1277, 78.1580),
    "Perambalur": (11.2333, 78.8833),
    "Ariyalur": (11.1401, 79.0786),
    "Pudukkottai": (10.3833, 78.8000),
    "Sivagangai": (9.8470, 78.4836),
    "Ramanathapuram": (9.3716, 78.8308),
    "Virudhunagar": (9.5851, 77.9570),
    "Tenkasi": (8.9595, 77.3152),
    "Tirunelveli": (8.7139, 77.7567),
    "Kanyakumari": (8.0883, 77.5385),
    "Nilgiris": (11.4064, 76.6932)
}

# =========================
# WEATHER FUNCTION
# =========================
def get_weather(lat, lon):
    api_key = "88e03feb2dacb5419df5acfaf9b3cc2a"

    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={api_key}&units=metric"

    try:
        res = requests.get(url, timeout=5).json()

        if str(res.get("cod")) != "200":
            return 30, 60

        return res['main']['temp'], res['main']['humidity']

    except:
        return 30, 60


# =========================
# AI EXPLANATION FUNCTION
# =========================
def generate_explanation(crop, temp, humidity, rainfall, soil):
    try:
        prompt = f"""
        A farmer wants to grow {crop}.

        Conditions:
        Soil: {soil}
        Temperature: {temp}°C
        Humidity: {humidity}%
        Rainfall: {rainfall}

        IMPORTANT RULES:
        - Each point must be 2–3 lines (detailed explanation)
        - Use simple farmer-friendly language
        - Do NOT give short answers

        OUTPUT FORMAT STRICTLY:

        English:

        1. Why this crop is suitable
        (Explain in 2–3 lines)

        2. Soil suitability
        (Explain in 2–3 lines)

        3. Climate suitability
        (Explain in 2–3 lines)

        4. Yield and benefits
        (Explain in 2–3 lines)

        Harvest Guide:

        - Step 1 (2 lines explanation)
        - Step 2 (2 lines explanation)
        - Step 3 (2 lines explanation)
        - Step 4 (2 lines explanation)
        - Step 5 (2 lines explanation)
        - Step 6 (optional if needed)

        Tamil:

        1. (தமிழில் 2–3 வரிகளில் விளக்கம்)
        2. (தமிழில் 2–3 வரிகளில் விளக்கம்)
        3. (தமிழில் 2–3 வரிகளில் விளக்கம்)
        4. (தமிழில் 2–3 வரிகளில் விளக்கம்)

        Harvest Guide:

        - (தமிழில் 2–3 வரிகள்)
        - (தமிழில் 2–3 வரிகள்)
        - (தமிழில் 2–3 வரிகள்)
        - (தமிழில் 2–3 வரிகள்)
        - (தமிழில் 2–3 வரிகள்)
        """

        response = client.chat.completions.create(
            model="llama3-70b-8192",   # 🔥 better quality output
            messages=[{"role": "user", "content": prompt}],
            timeout=6
        )

        text = response.choices[0].message.content

        # Safe parsing
        eng, tam = "", ""
        harvest_eng, harvest_tam = "", ""

        if "Tamil:" in text:
            eng_part, tam_part = text.split("Tamil:")

            if "Harvest Guide:" in eng_part:
                eng_main, harvest_eng = eng_part.split("Harvest Guide:")
            else:
                eng_main = eng_part

            if "Harvest Guide:" in tam_part:
                tam_main, harvest_tam = tam_part.split("Harvest Guide:")
            else:
                tam_main = tam_part

            eng = eng_main.replace("English:", "").strip()
            tam = tam_main.strip()

        return eng, tam, harvest_eng.strip(), harvest_tam.strip()

    except:
        return (
            """1. This crop is suitable for the given environmental conditions and helps ensure stable growth.
It adapts well to moisture and nutrient levels present in the soil.

2. The selected soil type provides the required nutrients and structure.
It supports strong root development and efficient water retention.

3. The climate conditions such as temperature and humidity are ideal.
These factors help in proper growth and disease resistance.

4. This crop offers good yield and economic value.
Farmers can expect consistent production and market demand.""",

            """1. இந்த பயிர் வழங்கப்பட்ட சூழ்நிலைகளுக்கு மிகவும் பொருத்தமானது.
இது மண் மற்றும் ஈரப்பதத்துடன் நன்றாக பொருந்தும்.

2. தேர்ந்தெடுக்கப்பட்ட மண் தேவையான ஊட்டச்சத்துகளை வழங்குகிறது.
வேர் வளர்ச்சிக்கு இது உதவுகிறது.

3. காலநிலை இந்த பயிருக்கு ஏற்றதாக உள்ளது.
இது ஆரோக்கியமான வளர்ச்சியை உறுதி செய்கிறது.

4. இந்த பயிர் நல்ல விளைச்சலை வழங்கும்.
சந்தையில் நல்ல மதிப்பு கிடைக்கும்.""",

            """- Harvest when crop reaches maturity stage.
Check color and texture before cutting.

- Use proper tools for harvesting.
Avoid damaging crops during cutting.

- Dry the harvested crops properly.
Remove excess moisture to prevent spoilage.

- Store in clean and dry place.
Protect from pests and moisture.

- Transport carefully to market.
Ensure quality is maintained.""",

            """- பயிர் முழுமையாக வளர்ந்தபின் அறுவடை செய்யவும்.
நிறம் மற்றும் தரத்தை சரிபார்க்கவும்.

- சரியான கருவிகளை பயன்படுத்தவும்.
பயிரை சேதப்படுத்தாமல் கவனமாக வெட்டவும்.

- அறுவடை செய்தபின் உலர்த்தவும்.
ஈரப்பதத்தை குறைக்கவும்.

- சுத்தமான இடத்தில் சேமிக்கவும்.
பூச்சி தாக்குதல் தவிர்க்கவும்.

- சந்தைக்கு கவனமாக கொண்டு செல்லவும்.
தரத்தை பாதுகாக்கவும்."""
        )



# 🔥 Decision Engine
def decision_engine(confidence, rainfall):
    if confidence > 90:
        return "High confidence – Safe to proceed with cultivation."
    elif rainfall < 100:
        return "Low rainfall – Irrigation support is required."
    else:
        return "Moderate conditions – Monitor crop regularly."


# 🔥 Risk Analysis
def risk_analysis(temp, rainfall):
    if rainfall < 80:
        return "High Risk – Low rainfall may affect yield."
    elif temp > 35:
        return "Medium Risk – High temperature stress possible."
    else:
        return "Low Risk – Suitable growing conditions."


# 🔥 Profit Estimation
def profit_estimation(crop):
    crop_price = {
        "rice": 2500,
        "maize": 2000,
        "wheat": 2200,
        "cotton": 3000
    }

    price = crop_price.get(crop.lower(), 2000)
    yield_estimate = 20  # demo

    return price * yield_estimate

# =========================
# MAIN VIEW
# =========================
def home(request):
    if request.method == "POST":
        soil = request.POST.get("soil")
        district = request.POST.get("district")
        rainfall_level = request.POST.get("rainfall")

        # Mapping
        N, P, K, ph = soil_map[soil]
        rainfall = rainfall_map[rainfall_level]

        # Weather
        lat, lon = district_coords[district]
        temp, humidity = get_weather(lat, lon)

        # Model prediction
        data = np.array([[N, P, K, temp, humidity, ph, rainfall]])

        probs = model.predict_proba(data)[0]
        top_indices = probs.argsort()[-3:][::-1]

        crops = [model.classes_[i] for i in top_indices]
        conf = [round(probs[i] * 100, 2) for i in top_indices]

        # 🔥 NEW FEATURES
        decision = decision_engine(conf[0], rainfall)
        risk = risk_analysis(temp, rainfall)
        profit = profit_estimation(crops[0])
        # ✅ SAVE TO DATABASE
        CropRecommendation.objects.create(
            soil=soil,
            district=district,
            rainfall=rainfall_level,
            temperature=temp,
            humidity=humidity,
            recommended_crop=crops[0],
            confidence=conf[0],
            profit=profit,
            risk=risk,
            decision=decision
        )

        # Explanation (existing)
        eng_exp, tam_exp, harvest_eng, harvest_tam = generate_explanation(
            crops[0], temp, humidity, rainfall, soil
        )

        return render(request, "input.html", {
            "result": True,
            "crop1": crops[0],
            "conf1": conf[0],
            "crop2": crops[1],
            "conf2": conf[1],
            "crop3": crops[2],
            "conf3": conf[2],
            "temp": temp,
            "humidity": humidity,
            "district": district,

            # 🔥 Added outputs
            "decision": decision,
            "risk": risk,
            "profit": profit,

            # Existing explanation
            "eng_exp": eng_exp,
            "tam_exp": tam_exp,
            "harvest_eng": harvest_eng,
            "harvest_tam": harvest_tam
        })

    return render(request, "input.html")