import pandas as pd
import numpy as np
from sklearn.preprocessing import OneHotEncoder, MinMaxScaler
import joblib

def load_and_preprocess_local(csv_path):
    print("📂 Loading dataset from local file...")
    df = pd.read_csv(csv_path)

    # Ensure required columns
    if "millis" not in df.columns or "provider" not in df.columns:
        raise ValueError("CSV must contain 'provider' and 'millis' columns.")

    df["latency"] = df["millis"]
    df["provider_id"] = df["provider"].astype("category").cat.codes

    # One-hot encode provider
    enc = OneHotEncoder(sparse_output=False)
    provider_encoded = enc.fit_transform(df[["provider"]])

    # Scale latency
    scaler = MinMaxScaler()
    latency_scaled = scaler.fit_transform(df[["latency"]])

    # Combine features
    features = np.hstack([provider_encoded, latency_scaled]).astype("float32")

    print(f"✅ Loaded {len(df)} rows -> {len(df)} samples, {features.shape[1]} features")
    return df, features, enc, scaler

def save_preprocessors(enc, scaler, prefix=""):
    joblib.dump(enc, f"{prefix}encoder.pkl")
    joblib.dump(scaler, f"{prefix}scaler.pkl")

def load_preprocessors(prefix=""):
    enc = joblib.load(f"{prefix}encoder.pkl")
    scaler = joblib.load(f"{prefix}scaler.pkl")
    return enc, scaler

