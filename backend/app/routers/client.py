from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.user import User
from ..models.prediction import Prediction
from ..schemas.prediction import PredictionCreate, PredictionResponse, PredictionResult
from ..utils.dependencies import get_current_client
from ..services.ml_service import ml_service

router = APIRouter(prefix="/client", tags=["Client"])

@router.post("/check-news", response_model=PredictionResult)
def check_news(
    prediction_data: PredictionCreate,
    current_user: User = Depends(get_current_client),
    db: Session = Depends(get_db)
):
    """
    Soumettre une news pour vérification.
    Accessible uniquement aux clients.
    """
    
    if not prediction_data.news_text or len(prediction_data.news_text.strip()) < 10:
        raise HTTPException(
            status_code=400,
            detail="News text must be at least 10 characters long"
        )
    
    # Appel du service ML
    ml_result = ml_service.predict_fake_news(prediction_data.news_text)
    
    # Enregistrer la prédiction en DB
    new_prediction = Prediction(
        user_id=current_user.id,
        news_text=prediction_data.news_text,
        result=ml_result["result"],
        confidence_score=ml_result["confidence_score"]
    )
    
    db.add(new_prediction)
    db.commit()
    db.refresh(new_prediction)
    
    return {
        "result": ml_result["result"],
        "confidence_score": ml_result["confidence_score"],
        "news_text": prediction_data.news_text
    }

@router.get("/history", response_model=List[PredictionResponse])
def get_history(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_client),
    db: Session = Depends(get_db)
):
    """
    Récupérer l'historique des analyses du client connecté.
    Pagination avec skip et limit.
    """
    
    predictions = db.query(Prediction)\
        .filter(Prediction.user_id == current_user.id)\
        .order_by(Prediction.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return predictions