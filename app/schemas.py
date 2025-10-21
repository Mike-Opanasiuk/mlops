from pydantic import BaseModel
from typing import List

class PredictRequest(BaseModel):
    texts: List[str]

class PredictResponseItem(BaseModel):
    label: str
    confidence: float

class PredictResponse(BaseModel):
    predictions: List[PredictResponseItem]
