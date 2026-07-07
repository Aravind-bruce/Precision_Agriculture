
#HTTTP POST SEND

import requests

data = {
    "disease": "Black Rot",
    "confidence": 90,
    "pesticide": "Neem Oil",
    "quantity": 18
}

requests.post("http://192.168.1.100:5000/data", json=data) #Rasperrypi IP

#pip install flask

#Raspeery pi python code

from flask import Flask, request, jsonify
import RPi.GPIO as GPIO
import time

app = Flask(__name__)

# GPIO Setup
RELAY_PIN = 17
GPIO.setmode(GPIO.BCM)
GPIO.setup(RELAY_PIN, GPIO.OUT)

@app.route('/data', methods=['POST'])
def receive_data():
    data = request.json

    disease = data.get("disease")
    confidence = data.get("confidence")
    quantity = data.get("quantity")

    print("Received:", data)

    # 🔥 LOGIC
    if confidence > 85:
        print("Spraying pesticide...")
        GPIO.output(RELAY_PIN, GPIO.HIGH)
        time.sleep(5)  # spray duration
        GPIO.output(RELAY_PIN, GPIO.LOW)

    return jsonify({"status": "done"})

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000)
    
#receives JSON, Checks confidence,Turns ON relay, Controls sprinkler

#HOW WIFI WORKS
#Django → sends HTTP request
#Raspberry Pi → runs local server
#Both connected to same WiFi
#👉 Communication happens via IP

#WHAT IF WIFI IS NOT AVAILABLE? (VERY IMPORTANT)
#✅ OPTION 1: Bluetooth
#Send data via Bluetooth serial
#Short range but works offline
#✅ OPTION 2: GSM (SIM Module)
#Use SIM800L module
#Send SMS / HTTP via mobile network
#✅ OPTION 3: SD Card / USB (Offline Batch)
#Store predictions locally
#Upload 


#ESP32 Arduno code

#include <WiFi.h>
#include <HTTPClient.h>

const char* ssid = "YOUR_WIFI";
const char* password = "YOUR_PASS";

int relayPin = 5;

void setup() {
  Serial.begin(115200);
  pinMode(relayPin, OUTPUT);

  WiFi.begin(ssid, password);

  while (WiFi.status() != WL_CONNECTED) {
    delay(1000);
    Serial.println("Connecting...");
  }

  Serial.println("Connected!");
}

void loop() {
  if (WiFi.status() == WL_CONNECTED) {

    HTTPClient http;
    http.begin("http://your-server/api"); // Django API

    int httpCode = http.GET();

    if (httpCode == 200) {
      String payload = http.getString();
      Serial.println(payload);

      // 🔥 SIMPLE LOGIC
      if (payload.indexOf("confidence\": 90") > 0) {
        digitalWrite(relayPin, HIGH);
        delay(5000);
        digitalWrite(relayPin, LOW);
      }
    }

    http.end();
  }

  delay(10000);
}


#Main thing:
#    We designed the system using a REST-based architecture where the AI system acts as a decision server 
#    and the microcontroller acts as an execution client