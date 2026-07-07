import pandas as pd
import numpy as np
import pickle
import os

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# =========================
# LOAD DATASET
# =========================
data_path = "data/Crop_recommendation.csv"
df = pd.read_csv(data_path)

print("Dataset Loaded Successfully!")
print(df.head())

# =========================
# FEATURES & LABEL
# =========================
X = df[['N','P','K','temperature','humidity','ph','rainfall']]
y = df['label']

# =========================
# TRAIN / TEST SPLIT
# =========================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# =========================
# MODEL
# =========================
model = RandomForestClassifier(
    n_estimators=150,
    max_depth=None,
    random_state=42
)

# =========================
# TRAIN MODEL
# =========================
model.fit(X_train, y_train)

# =========================
# EVALUATE
# =========================
y_pred = model.predict(X_test)
accuracy = accuracy_score(y_test, y_pred)

print(f"\nModel Accuracy: {round(accuracy*100, 2)}%")

# =========================
# SAVE MODEL
# =========================
os.makedirs("model", exist_ok=True)

model_path = "model/crop_model.pkl"
with open(model_path, "wb") as f:
    pickle.dump(model, f)

print(f"\nModel saved at: {model_path}")