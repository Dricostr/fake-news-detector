from pydantic import BaseModel
from datetime import datetime

class PredictionCreate(BaseModel):
    news_text: str

class PredictionResponse(BaseModel):
    id: int
    news_text: str
    result: str
    confidence_score: float
    created_at: datetime
    user_id: int
    
    class Config:
        from_attributes = True

class PredictionResult(BaseModel):
    result: str
    confidence_score: float
    news_text: str


