import base64
import requests
import json
import time
import re
from django.shortcuts import render
from django.http import JsonResponse
from django.utils import timezone
from .models import PlantCatalog
from groq import Groq

# -----------------------------
# API KEYS & URLs
# -----------------------------
import os
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.getenv("HF_API_KEY")
MODEL_ID_HF = os.getenv(
    "MODEL_ID_HF",
    "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"
)

HF_URL = f"https://router.huggingface.co/hf-inference/models/{MODEL_ID_HF}"

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
client = Groq(api_key=GROQ_API_KEY)

# -----------------------------
# Helper: AI Query (Deep Context)
# -----------------------------
def query_ai(user_input):
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a Master Plant Surgeon and Agronomist. Explain diseases simply but with extreme technical depth for prevention and treatment."},
                {"role": "user", "content": user_input}
            ],
            model="llama-3.3-70b-versatile",
            temperature=0.1, 
            max_tokens=2000,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"⚠️ AI Error: {str(e)}"

# -----------------------------
# Helper: Premium HTML Formatter
# -----------------------------
def clean_markdown_to_html(text):
    # 1. Neon Highlighting for keywords
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong style='color:#00ff7f;'>\1</strong>", text)
    
    # 2. Section Headers (Modern Tab Style)
    text = re.sub(r"^###\s*(.+)", r"<div style='background:linear-gradient(90deg, #113311, #0b0b0b); padding:12px; border-left:6px solid #00ff7f; margin:25px 0 10px 0; font-weight:bold; color:#00ff7f; border-radius:0 10px 10px 0;'>🧬 \1</div>", text, flags=re.MULTILINE)
    
    # 3. Bullet Points with specialized icons
    text = re.sub(r"^\s*[\*\-]\s*(.+)", r"<li style='margin-bottom:12px; list-style:none; padding-left:25px; border-left:1px solid #444; position:relative;'><span style='position:absolute; left:5px; color:#00ff7f;'>✔</span> \1</li>", text, flags=re.MULTILINE)
    
    # 4. Final grouping into lists
    text = re.sub(r"((<li.*?>.*?</li>\s*)+)", r"<ul style='padding-left: 0; color: #f0fff0; font-size:1rem; line-height:1.6;'>\1</ul>", text, flags=re.DOTALL)
    
    return text.replace("\n", "<br>")

# -----------------------------
# Helper: Pesticide & Dosage DB
# -----------------------------
def get_pesticide_recommendation(disease, percentage):
    pesticide_db = {
        "Powdery mildew": {"pesticide": "Sulfur-based fungicide", "base_qty": 30, "safety": "Apply when temp is below 30°C to avoid leaf burn."},
        "Leaf Spot": {"pesticide": "Copper oxychloride", "base_qty": 25, "safety": "Do not spray during full sun; use early morning."},
        "Rust": {"pesticide": "Mancozeb", "base_qty": 20, "safety": "Highly effective but keep away from water sources."},
        "Bacterial Blight": {"pesticide": "Streptomycin", "base_qty": 15, "safety": "Medical grade; follow dilution strictly."},
        "Early blight": {"pesticide": "Chlorothalonil", "base_qty": 20, "safety": "Protective fungicide; best applied before heavy rain."},
        "Late blight": {"pesticide": "Metalaxyl-M", "base_qty": 25, "safety": "Systemic action; enters plant tissues for deep cure."},
    }
    default = {"pesticide": "Organic Neem Oil Solution", "base_qty": 20, "safety": "Safe for most crops; repeat every 7 days."}
    info = pesticide_db.get(disease, default)
    return {
        "pesticide": info["pesticide"], 
        "quantity": round(info["base_qty"] * (percentage / 100), 2),
        "safety": info["safety"]
    }

# -----------------------------
# View: Upload & Predict
# -----------------------------
def upload_view(request):
    context = {}
    if request.method == "POST" and request.FILES.get("image"):
        image = request.FILES["image"]
        try:
            # --- 1. Vision AI Prediction ---
            image_bytes = image.read()
            image_b64 = base64.b64encode(image_bytes).decode("utf-8")
            payload = {"inputs": image_b64}
            headers = {"Authorization": f"Bearer {HF_API_KEY}", "Content-Type": "application/json"}
            
            response = requests.post(HF_URL, headers=headers, json=payload, timeout=30)
            result = response.json()

            if isinstance(result, list) and result:
                for r in result: r["score"] = round(r["score"] * 100, 2)
                context["result"] = result
                top_pred = result[0]["label"]
                top_score = result[0]["score"]

                # --- 2. THE ULTIMATE PROMPT (Misses Nothing) ---
                prompt = f"""
                Provide a complete Botanical Audit for: {top_pred} (Confidence: {top_score}%).
                You MUST cover: What it is, How it happens, Symptoms, Prevention, and Treatment.
                Structure exactly as follows for English and Tamil:

                ===ENGLISH===
                ### 1. CORE DIAGNOSIS: WHAT IS IT?
                **Definition:** [Clear explanation of the disease]
                **Pathogen Type:** [Fungal/Viral/Bacterial/Pest]
                **Affected Parts:** [Leaves/Stem/Fruit/Roots]

                ### 2. ETIOLOGY: HOW IT OCCURS?
                **Primary Cause:** [The specific fungus or bacteria name]
                **Transmission:** [How it spread to your plant - Soil/Wind/Water?]
                **Environmental Triggers:** [Temperature & Humidity conditions]

                ### 3. CLINICAL SYMPTOMS
                * [Detailed visual sign 1]
                * [Detailed visual sign 2]
                * [Growth impact description]

                ### 4. PREVENTION: PROACTIVE STEPS
                * [Cultural practice 1: Pruning/Watering]
                * [Soil management step]
                * [Future crop rotation advice]

                ### 5. AI VERDICT & TREATMENT
                **Survival Chance:** [High/Medium/Low]
                **Organic Remedy:** [Home-made/Natural fix]
                **Chemical Remedy:** [Active ingredients recommended]

                ===TAMIL===
                [Full technical translation of all 5 sections above into agricultural Tamil]
                """
                
                ai_response = query_ai(prompt)

                # --- 3. Split & Cleanup ---
                parts = ai_response.split("===TAMIL===")
                en_raw = parts[0].replace("===ENGLISH===", "").strip()
                ta_raw = parts[1].strip() if len(parts) > 1 else ai_response

                # --- 4. Visual Badges & UI Elements ---
                p_info = get_pesticide_recommendation(top_pred, top_score)
                from datetime import datetime
                import json
                
                # 📡 Prepare IoT Data Packet
                iot_data = {
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "disease": top_pred,
                    "confidence": top_score,
                    "pesticide": p_info['pesticide'],
                    "quantity_ml_per_l": p_info['quantity']
                }
                
                # 🖥️ Print to Terminal (Demo Purpose)
                print("\n" + "="*50)
                print("📡 REAL-TIME IoT DATA TRANSMISSION")
                print(json.dumps(iot_data, indent=4))
                print("="*50 + "\n")
                sev_color = "#ff3131" if top_score > 80 else "#ff9100" if top_score > 55 else "#00ff88"
                
                # Dynamic Dosage Card
                dosage_card_en = f"""
                <div style='border:2px solid {sev_color}; padding:20px; border-radius:15px; margin-top:30px; background:rgba(0,0,0,0.9); box-shadow:0 0 15px {sev_color}44;'>
                    <h4 style='color:{sev_color}; text-shadow:0 0 5px {sev_color};'>💊 DOSAGE & SAFETY PROTOCOL</h4>
                    <p><strong>Primary Pesticide:</strong> {p_info['pesticide']}</p>
                    <p><strong>Calculated Amount:</strong> <span style='font-size:1.5rem; color:#00ff7f;'>{p_info['quantity']} ml/L</span></p>
                    <hr style='border:0.5px solid #333;'>
                    <p style='font-style:italic; font-size:0.9rem;'>⚠️ <strong>Safety:</strong> {p_info['safety']}</p>
                </div>
                """

                dosage_card_ta = f"""
                <div style='border:2px solid {sev_color}; padding:20px; border-radius:15px; margin-top:30px; background:rgba(0,0,0,0.9); box-shadow:0 0 15px {sev_color}44;'>
                    <h4 style='color:{sev_color};'>💊 மருந்து அளவு மற்றும் பாதுகாப்பு</h4>
                    <p><strong>பரிந்துரைக்கப்பட்ட மருந்து:</strong> {p_info['pesticide']}</p>
                    <p><strong>தேவையான அளவு:</strong> <span style='font-size:1.5rem; color:#00ff7f;'>{p_info['quantity']} ml/L</span></p>
                    <hr style='border:0.5px solid #333;'>
                    <p style='font-style:italic; font-size:0.9rem;'>⚠️ <strong>பாதுகாப்பு:</strong> {p_info['safety']}</p>
                </div>
                """

                context["details_en"] = clean_markdown_to_html(en_raw) + dosage_card_en
                context["details_ta"] = clean_markdown_to_html(ta_raw) + dosage_card_ta
                context["top_prediction"] = top_pred

                # 5. Log Entry
                PlantCatalog.objects.create(image=image, prediction=top_pred, score=top_score, uploaded_at=timezone.now())

        except Exception as e:
            context["error"] = f"Diagnostic Engine Error: {str(e)}"

    return render(request, "upload.html", context)

# ... (Home, Catalog, Sprinkler views remain standard) ...

# -----------------------------
# Other Standard Views
# -----------------------------
def chat_view(request):
    return render(request, "chat.html")

def get_response(request):
    user_input = request.GET.get("message", "")
    if not user_input.strip():
        return JsonResponse({"reply": "Please ask a question."})
    return JsonResponse({"reply": query_ai(user_input)})

def home(request):
    return render(request, 'home.html')

def catalog_view(request):
    catalog_items = PlantCatalog.objects.all().order_by("-uploaded_at")
    return render(request, "catalog.html", {"catalog_items": catalog_items})

def sprinkler_view(request):
    return render(request, "sprinkler.html")

import pickle
import numpy as np
import requests
from django.shortcuts import render
from groq import Groq
from recommendation.models import CropRecommendation

# =========================
# LOAD MODEL
# =========================
model = pickle.load(open("model/crop_model.pkl", "rb"))

# =========================
# GROQ CLIENT
# =========================
client = Groq(api_key="GROQ_CLIENT")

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
# def home_recommend(request):
#     if request.method == "POST":
#         soil = request.POST.get("soil")
#         district = request.POST.get("district")
#         rainfall_level = request.POST.get("rainfall")

#         # Mapping
#         N, P, K, ph = soil_map[soil]
#         rainfall = rainfall_map[rainfall_level]

#         # Weather
#         lat, lon = district_coords[district]
#         temp, humidity = get_weather(lat, lon)

#         # Model prediction
#         data = np.array([[N, P, K, temp, humidity, ph, rainfall]])

#         probs = model.predict_proba(data)[0]
#         top_indices = probs.argsort()[-3:][::-1]

#         crops = [model.classes_[i] for i in top_indices]
#         conf = [round(probs[i] * 100, 2) for i in top_indices]

#         # 🔥 NEW FEATURES
#         decision = decision_engine(conf[0], rainfall)
#         risk = risk_analysis(temp, rainfall)
#         profit = profit_estimation(crops[0])
#         timeline = generate_timeline(crops[0], temp, humidity, rainfall)
#         # ✅ SAVE TO DATABASE
#         CropRecommendation.objects.create(
#             soil=soil,
#             district=district,
#             rainfall=rainfall_level,
#             temperature=temp,
#             humidity=humidity,
#             recommended_crop=crops[0],
#             confidence=conf[0],
#             profit=profit,
#             risk=risk,
#             decision=decision
#         )

#         # Explanation (existing)
#         eng_exp, tam_exp, harvest_eng, harvest_tam = generate_explanation(
#             crops[0], temp, humidity, rainfall, soil
#         )

#         return render(request, "input.html", {
#             "result": True,
#             "crop1": crops[0],
#             "conf1": conf[0],
#             "crop2": crops[1],
#             "conf2": conf[1],
#             "crop3": crops[2],
#             "conf3": conf[2],
#             "temp": temp,
#             "humidity": humidity,
#             "district": district,

#             # 🔥 Added outputs
#             "decision": decision,
#             "risk": risk,
#             "profit": profit,
#             "timeline": timeline,
#             # Existing explanation
#             "eng_exp": eng_exp,
#             "tam_exp": tam_exp,
#             "harvest_eng": harvest_eng,
#             "harvest_tam": harvest_tam
#         })

#     return render(request, "input.html")


from django.shortcuts import render
from .models import PlantCatalog
from recommendation.models import CropRecommendation # Importing from the other app

from django.db.models import Sum, Avg

from django.db.models import Sum, Avg, Count
from django.shortcuts import render
from .models import PlantCatalog
from recommendation.models import CropRecommendation

from django.db.models import Avg, Sum, Count

def dashboard_view(request):
    # --- DISEASE DATA ---
    all_diseases = PlantCatalog.objects.all().order_by('-uploaded_at')
    latest_disease = all_diseases.first()
    total_scans = all_diseases.count()

    # --- RECOMMENDATION DATA ---
    all_recs = CropRecommendation.objects.all().order_by('-created_at')
    total_recs = all_recs.count()
    
    # --- LIFETIME ANALYTICS (Aggregations) ---
    lifetime_profit = all_recs.aggregate(Sum('profit'))['profit__sum'] or 0
    avg_humidity = all_recs.aggregate(Avg('humidity'))['humidity__avg'] or 0
    avg_temp = all_recs.aggregate(Avg('temperature'))['temperature__avg'] or 0
    
    # --- ADDING AVERAGE PERCENTAGE (Confidence) ---
    # Calculating average confidence from Crop Recommendations
    avg_conf_rec = all_recs.aggregate(Avg('confidence'))['confidence__avg'] or 0
    # Calculating average score from Disease Scans
    avg_conf_dis = all_diseases.aggregate(Avg('score'))['score__avg'] or 0
    
    # Combined Average Percentage for the Dashboard
    if total_scans > 0 and total_recs > 0:
        avg_percentage = (avg_conf_rec + avg_conf_dis) / 2
    else:
        avg_percentage = avg_conf_rec or avg_conf_dis or 0

    # Find the most frequent soil type
    popular_soil = all_recs.values('soil').annotate(count=Count('soil')).order_by('-count').first()
    top_soil = popular_soil['soil'] if popular_soil else "N/A"

    # Find the most recommended crop (Visual bonus for your dashboard)
    popular_crop = all_recs.values('recommended_crop').annotate(count=Count('recommended_crop')).order_by('-count').first()
    top_crop = popular_crop['recommended_crop'] if popular_crop else "N/A"

    context = {
        'latest_disease': latest_disease,
        'all_diseases': all_diseases, 
        'all_recs': all_recs,         
        'total_scans': total_scans,
        'total_recs': total_recs,
        'lifetime_profit': round(lifetime_profit, 2),
        'avg_humidity': round(avg_humidity, 1),
        'avg_temp': round(avg_temp, 1),
        'avg_percentage': round(avg_percentage, 1), # <--- New Variable
        'top_soil': top_soil,
        'top_crop': top_crop,
        'result_score': latest_disease.score if latest_disease else 0,
        'top_prediction': latest_disease.prediction if latest_disease else "System Ready",
    }
    
    return render(request, 'dashboard.html', context)

def generate_timeline(crop, temp, humidity, rainfall):

    try:
        prompt = f"""
        A farmer wants to grow {crop}.

        Conditions:
        Temperature: {temp}°C
        Humidity: {humidity}%
        Rainfall: {rainfall}

        Generate a farming timeline.

        RULES:
        - Give 5 to 6 steps
        - Each step must include time (Day/Week)
        - Keep it practical and simple

        OUTPUT FORMAT:
        - Step 1: ...
        - Step 2: ...
        - Step 3: ...
        - Step 4: ...
        - Step 5: ...
        """

        response = client.chat.completions.create(
            model="llama3-70b-8192",
            messages=[{"role": "user", "content": prompt}],
            timeout=5
        )

        text = response.choices[0].message.content

        # Convert to list
        steps = [line.strip() for line in text.split("\n") if line.strip()]

        return steps

    except:
        return [
            "Day 1-5: Land preparation",
            "Day 7-10: Sowing",
            "Day 15: Irrigation",
            "Day 25: Fertilizer",
            "Day 35: Monitoring",
            "Day 60+: Harvest"
        ]
        
        
# --- ADD THESE NEW UTILITY FUNCTIONS ---

# --- REFINED UTILITY FUNCTIONS ---

def predict_actual_profit(crop, soil, temp, rainfall_level, confidence):
    """Predicts profit and provides specific logic-based reasons."""
    market_rates = {
        'rice': 45000, 'maize': 28000, 'chickpea': 35000, 'kidneybeans': 40000,
        'pigeonpeas': 38000, 'mothbeans': 32000, 'mungbean': 36000, 'blackgram': 37000,
        'lentil': 34000, 'pomegranate': 120000, 'banana': 85000, 'mango': 150000,
        'grapes': 200000, 'watermelon': 40000, 'muskmelon': 45000, 'apple': 180000,
        'orange': 90000, 'papaya': 70000, 'coconut': 110000, 'cotton': 65000,
        'jute': 42000, 'coffee': 130000
    }
    base_val = market_rates.get(crop.lower(), 30000)
    
    reasons = []
    yield_mod = 1.0
    
    # Soil Reasoning
    if soil == "Black": 
        yield_mod += 0.15
        reasons.append("High Nutrient Retention (Black Soil): +15% Yield")
    elif soil == "Sandy":
        yield_mod -= 0.10
        reasons.append("Low Moisture Retention (Sandy Soil): -10% Yield")
    else:
        reasons.append(f"Standard Yield factor for {soil} soil type.")
        
    # Weather/Operational Cost Reasoning
    op_cost = 5000
    if float(temp) > 33: 
        op_cost += 2500
        reasons.append("Heat Stress Mitigation (Irrigation): -₹2500")
    
    if rainfall_level == "Low":
        op_cost += 1500
        reasons.append("Low Rainfall Supplement Cost: -₹1500")

    # Confidence Adjustment
    conf_factor = (float(confidence) / 100)
    if conf_factor < 0.90:
        reasons.append(f"Model Uncertainty Buffer: {round((1-conf_factor)*100)}% Risk Deduction")

    final_profit = (base_val * yield_mod * conf_factor) - op_cost
    return round(final_profit, 2), reasons

# --- MAIN RECOMMENDATION VIEW ---

def home_recommend(request):
    if request.method == "POST":
        soil = request.POST.get("soil")
        district = request.POST.get("district")
        rainfall_level = request.POST.get("rainfall")

        # 1. Weather and Model Prediction Logic
        lat, lon = district_coords.get(district, (11.0, 77.0))
        temp, humidity = get_weather(lat, lon)
        N, P, K, ph = soil_map.get(soil, [50, 40, 40, 6.5])
        rainfall_val = rainfall_map.get(rainfall_level, 100)

        data = np.array([[N, P, K, temp, humidity, ph, rainfall_val]])
        probs = model.predict_proba(data)[0]
        top_indices = probs.argsort()[-3:][::-1]

        crops = [model.classes_[i] for i in top_indices]
        conf = [round(probs[i] * 100, 2) for i in top_indices]

        # 2. Dynamic Intelligence Calls
        decision = decision_engine(conf[0], rainfall_val)
        risk = risk_analysis(temp, rainfall_val)
        
        # New Predictive Profit & Reasons
        predicted_money, profit_reasons = predict_actual_profit(crops[0], soil, temp, rainfall_level, conf[0])
        
        # Dynamic AI Timeline
        timeline = generate_timeline(crops[0], temp, humidity, rainfall_level)

        # 3. Save to Database
        CropRecommendation.objects.create(
            soil=soil, district=district, rainfall=rainfall_level,
            temperature=temp, humidity=humidity,
            recommended_crop=crops[0], confidence=conf[0],
            profit=predicted_money, risk=risk, decision=decision
        )

        # 4. AI Explanation (Bilingual)
        eng_exp, tam_exp, harvest_eng, harvest_tam = generate_explanation(
            crops[0], temp, humidity, rainfall_val, soil
        )

        return render(request, "input.html", {
            "result": True,
            "district": district,
            "crop1": crops[0], "conf1": conf[0],
            "crop2": crops[1], "conf2": conf[1],
            "crop3": crops[2], "conf3": conf[2],
            "temp": temp, "humidity": humidity,
            "decision": decision,
            "risk": risk,
            "profit": predicted_money,
            "profit_reasons": profit_reasons, # Send the list to HTML
            "timeline": timeline,
            "eng_exp": eng_exp, "tam_exp": tam_exp,
            "harvest_eng": harvest_eng, "harvest_tam": harvest_tam
        })

    return render(request, "input.html")