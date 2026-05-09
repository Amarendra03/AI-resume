# File: auth/__init__.py
from .routes_user import router as router_user
from .routes_admin import router as router_admin

# MongoDB - No table creation needed (collections created automatically)
def create_tables():
    """Deprecated: MongoDB collections are created automatically"""
    pass

__all__ = ["router_user", "router_admin", "create_tables"]
