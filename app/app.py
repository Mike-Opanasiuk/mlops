import os, json, joblib
from fastapi import FastAPI
from app.schemas import PredictRequest, PredictResponse, PredictResponseItem
from sklearn.linear_model import LogisticRegression
from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np

MODEL_PATH = os.getenv("MODEL_PATH", "models/csq_model.joblib")
VECT_PATH  = os.getenv("VECT_PATH",  "models/vectorizer.joblib")
LABEL_MAP  = os.getenv("LABEL_MAP",  "models/label_map.json")

app = FastAPI(title="CSQ Classifier API", version="1.0")

clf: LogisticRegression = joblib.load(MODEL_PATH)
vectorizer: TfidfVectorizer = joblib.load(VECT_PATH)
with open(LABEL_MAP, "r", encoding="utf-8") as f:
    label_map = json.load(f)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    X = vectorizer.transform(req.texts)
    probs = clf.predict_proba(X)
    idxs = np.argmax(probs, axis=1)
    labels = [clf.classes_[i] for i in idxs]
    confs  = [float(probs[i, idxs[i]]) for i in range(len(req.texts))]
    return PredictResponse(
        predictions=[PredictResponseItem(label=l, confidence=c)
                     for l, c in zip(labels, confs)]
    )
