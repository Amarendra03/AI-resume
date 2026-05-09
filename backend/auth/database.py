# File: auth/database.py
# MongoDB - No SQLAlchemy session needed
# This file is kept for backward compatibility but is not used with MongoDB
# All database operations use Beanie ODM directly

# Deprecated: get_db() is not needed with MongoDB/Beanie
# Use Beanie models directly: await User.find_one(...)
def get_db():
    """Deprecated: MongoDB uses Beanie, no session needed"""
    raise NotImplementedError("MongoDB uses Beanie ODM. Use models directly instead of get_db()")

# Deprecated: Base is not needed with MongoDB
Base = None

# Deprecated: engine is not needed with MongoDB
engine = None
