from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
# Temporary authentication function
async def get_current_user_temp():
    """Temporary authentication function"""
    return None
from app.models.interview import Interview

router = APIRouter()

@router.get("/")
def list_reports(user=Depends(get_current_user_temp), db: Session = Depends(get_db)):
    rows = db.query(Interview).filter(Interview.user_id == user.id).order_by(Interview.created_at.desc()).all()
    return {"items": [{"id": r.id, "tech_score": r.tech_score, "confidence_score": r.confidence_score, "created_at": r.created_at} for r in rows]}
