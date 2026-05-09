from fastapi import APIRouter

router = APIRouter()

@router.get("/test")
def test_endpoint():
    """Simple test endpoint"""
    return {"message": "Test endpoint working", "status": "success"}

@router.get("/test-db")
def test_db_endpoint():
    """Test database connection"""
    try:
        from app.db.session import get_db
        from app.models.resume_mongodb import Resume
        
        db = next(get_db())
        resumes = db.query(Resume).all()
        
        return {
            "message": "Database connection working",
            "resume_count": len(resumes),
            "status": "success"
        }
    except Exception as e:
        return {
            "message": f"Database error: {str(e)}",
            "status": "error"
        }

