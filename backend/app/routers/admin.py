from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List
from ..database import get_db
from ..models.user import User
from ..models.prediction import Prediction
from ..schemas.user import UserResponse
from ..schemas.prediction import PredictionResponse
from ..utils.dependencies import get_current_admin

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users", response_model=List[UserResponse])
def get_all_users(
    skip: int = 0,
    limit: int = 50,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Récupérer la liste de tous les utilisateurs.
    Accessible uniquement aux admins.
    """
    
    users = db.query(User)\
        .order_by(User.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return users

@router.get("/predictions", response_model=List[PredictionResponse])
def get_all_predictions(
    skip: int = 0,
    limit: int = 50,
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Récupérer toutes les analyses effectuées.
    Accessible uniquement aux admins.
    """
    
    predictions = db.query(Prediction)\
        .order_by(Prediction.created_at.desc())\
        .offset(skip)\
        .limit(limit)\
        .all()
    
    return predictions

@router.get("/stats")
def get_statistics(
    current_admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Statistiques globales de l'application.
    Accessible uniquement aux admins.
    """
    
    total_users = db.query(func.count(User.id)).scalar()
    total_predictions = db.query(func.count(Prediction.id)).scalar()
    
    fake_count = db.query(func.count(Prediction.id))\
        .filter(Prediction.result == "fake")\
        .scalar()
    
    real_count = db.query(func.count(Prediction.id))\
        .filter(Prediction.result == "real")\
        .scalar()
    
    return {
        "total_users": total_users,
        "total_predictions": total_predictions,
        "fake_news_count": fake_count,
        "real_news_count": real_count,
        "fake_percentage": round((fake_count / total_predictions * 100), 2) if total_predictions > 0 else 0
    }