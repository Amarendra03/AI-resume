# MongoDB - No SQLAlchemy Base needed
# This file is kept for backward compatibility but is not used with MongoDB
# All models use Beanie Document instead of SQLAlchemy Base

# Deprecated: Base is not needed with MongoDB
Base = None

# Deprecated: engine is not needed with MongoDB
engine = None
SessionLocal = None

# Deprecated: get_db() is not needed with MongoDB/Beanie
def get_db():
    """Deprecated: MongoDB uses Beanie, no session needed"""
    raise NotImplementedError("MongoDB uses Beanie ODM. Use models directly instead of get_db()")
