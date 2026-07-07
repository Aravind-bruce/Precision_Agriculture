# Precision Agriculture System

> An AI-Powered Smart Farming Platform for Plant Disease Detection, Crop Recommendation, and Intelligent Irrigation.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-5.x-success)
![TensorFlow](https://img.shields.io/badge/TensorFlow-Deep%20Learning-orange)
![Machine Learning](https://img.shields.io/badge/Machine-Learning-brightgreen)
![IoT](https://img.shields.io/badge/IoT-Smart%20Sprinkler-blueviolet)
![License](https://img.shields.io/badge/License-MIT-green)

---

# Overview

**Precision Agriculture System** is an AI-driven smart farming platform designed to help farmers make data-driven decisions throughout the crop lifecycle. The platform integrates **Machine Learning, Deep Learning, Computer Vision, IoT, and Generative AI** to detect plant diseases, recommend suitable crops, provide agricultural guidance, and automate irrigation using a smart sprinkler system.

The objective is to improve agricultural productivity while minimizing water usage, crop loss, and unnecessary fertilizer or pesticide application.

---

# Features

## Plant Disease Prediction

* Upload crop leaf images
* AI-powered disease detection
* Healthy vs Diseased classification
* Confidence score prediction
* Disease information
* Causes and symptoms
* Treatment suggestions
* Preventive measures

---

## Smart Crop Recommendation

Recommendations based on:

* Nitrogen (N)
* Phosphorus (P)
* Potassium (K)
* Soil pH
* Rainfall
* Temperature
* Humidity

Provides:

* Best crop recommendation
* Crop suitability score
* Alternative crops
* Growing recommendations

---

## AI Farming Assistant

Integrated AI chatbot for:

* Disease explanation
* Fertilizer guidance
* Organic farming suggestions
* Pest management
* Crop cultivation techniques
* Seasonal farming advice
* Smart agriculture recommendations

---

## Smart Sprinkler System

IoT-based irrigation automation using:

* Soil Moisture Sensor
* Temperature Sensor
* Humidity Sensor
* Rain Detection
* Water Level Monitoring

Features:

* Automatic sprinkler control
* Real-time monitoring
* Water conservation
* Smart irrigation scheduling
* Manual control option

---

## Farmer Dashboard

* Disease Prediction History
* Crop Recommendation History
* Irrigation Status
* Weather Information
* Water Usage Analytics
* AI Suggestions

---

# System Architecture

```text
                    Farmer
                      │
                      ▼
             Web Application (Django)
                      │
     ┌────────────────┼────────────────┐
     ▼                ▼                ▼
Plant Disease     Crop Recommendation    AI Assistant
Prediction              Engine
     │                │                │
TensorFlow CNN      ML Model       Groq LLaMA
     │                │                │
     └────────────────┼────────────────┘
                      ▼
              Decision Engine
                      │
                      ▼
          Smart Irrigation Controller
                      │
                      ▼
         IoT Smart Sprinkler System
```

---

# Technology Stack

## Frontend

* HTML5
* CSS3
* Bootstrap
* JavaScript

## Backend

* Python
* Django

## Artificial Intelligence

* TensorFlow
* Keras
* Scikit-learn
* Groq LLaMA
* Hugging Face Inference API

## Computer Vision

* CNN
* MobileNetV2
* OpenCV
* Pillow

## IoT

* ESP32 / Arduino
* Soil Moisture Sensor
* Relay Module
* Smart Sprinkler
* Temperature & Humidity Sensor

## Database

* SQLite
* Django ORM

---

# Project Structure

```text
Precision_Agriculture/

│── disease_predict/
│── recommendation/
│── sprinkler/
│── templates/
│── static/
│── media/
│── models/
│── datasets/
│── manage.py
│── requirements.txt
│── README.md
```

---

# System Workflow

```text
Farmer Uploads Leaf Image
            │
            ▼
Image Preprocessing
            │
            ▼
Deep Learning Model
            │
            ▼
Disease Prediction
            │
            ▼
Treatment Recommendation
            │
            ▼
AI Farming Guidance
```

---

# Crop Recommendation Workflow

```text
Farmer Inputs Soil Data
            │
            ▼
Data Validation
            │
            ▼
Machine Learning Model
            │
            ▼
Best Crop Prediction
            │
            ▼
Farming Recommendations
```

---

# Smart Irrigation Workflow

```text
Soil Moisture Sensor
            │
            ▼
IoT Controller
            │
            ▼
Decision Engine
            │
      Moisture Low?
       │          │
      Yes         No
       │          │
Activate        Keep OFF
Sprinkler
```

---

# ⚙️ Installation

## Clone Repository

```bash
git clone https://github.com/Aravind-bruce/Precision_Agriculture.git

cd Precision_Agriculture
```

---

## Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## Install Dependencies

```bash
pip install -r requirements.txt
```

---

## Configure Environment Variables

Create a `.env` file.

```env
HF_API_KEY=your_huggingface_api_key
GROQ_API_KEY=your_groq_api_key
MODEL_ID_HF=linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification
SECRET_KEY=your_django_secret_key
DEBUG=True
```

---

## Run the Server

```bash
python manage.py migrate
python manage.py runserver
```

Visit:

```
http://127.0.0.1:8000
```

---

# Screenshots

Include screenshots of:

* Home Page
* Disease Detection
* Crop Recommendation
* AI Chat Assistant
* Smart Sprinkler Dashboard
* Prediction Results
* Farmer Dashboard

---

# Future Enhancements

* Real-Time Weather API Integration
* Drone-Based Crop Monitoring
* Satellite Image Analysis
* AI Yield Prediction
* Fertilizer Optimization
* Pest Detection using Computer Vision
* Mobile Application (Android & iOS)
* Multi-Language Support
* Voice-Based AI Assistant
* Cloud-Based IoT Monitoring

---

# Applications

* Smart Farming
* Precision Agriculture
* Greenhouse Automation
* Agricultural Research
* Sustainable Irrigation
* Crop Health Monitoring
* Water Resource Management
* Farm Decision Support Systems

---

# Contributing

Contributions are welcome.

1. Fork this repository.
2. Create a feature branch.
3. Commit your changes.
4. Push to your branch.
5. Submit a Pull Request.

---

# License

This project is licensed under the MIT License.

---

# Author

**Aravind Bruce**

Artificial Intelligence & Data Science Engineer

GitHub: https://github.com/Aravind-bruce

---

# ⭐ Support

If you found this project useful, consider giving it a **Star ⭐** on GitHub. Your support helps improve the project and encourages future development.
