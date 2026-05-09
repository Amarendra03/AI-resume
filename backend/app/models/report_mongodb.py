"""
MongoDB Report model using Beanie ODM
"""
from beanie import Document, Indexed
from pydantic import Field
from datetime import datetime
from typing import Optional, Dict, Any

class Report(Document):
    """Report model for MongoDB"""
    user_id: int
    summary: Dict[str, Any]  # {tips:[], gaps:[], badges:[]}
    scores: Optional[Dict[str, float]] = None  # {tech: x, comms: y, body: z}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "reports"
        indexes = ["user_id"]

