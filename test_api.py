import requests
import json

API_KEY = "AIzaSyBK9o4bCKSc7azOgeBlBd0E9OZT0DJPSxo"

# Endpoint to list models
url = f"https://generativelanguage.googleapis.com/v1/models?key={API_KEY}"

try:
    response = requests.get(url)
    response.raise_for_status()

    data = response.json()

    print("\n✅ Available Models:\n")

    for model in data.get("models", []):
        print(f"🔹 Name: {model.get('name')}")
        print(f"   Display Name: {model.get('displayName')}")
        print(f"   Description: {model.get('description')}")
        print(f"   Supported Methods: {model.get('supportedGenerationMethods')}")
        print("-" * 50)

except Exception as e:
    print(f"❌ Error: {str(e)}")