# File: auth/example_usage.py
"""
Example usage of the authentication module
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from . import router_user, router_admin, create_tables
from .config import settings

# Create FastAPI app
app = FastAPI(title="Authentication API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router_user)
app.include_router(router_admin)

# Create database tables
create_tables()

@app.get("/")
async def root():
    return {"message": "Authentication API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
