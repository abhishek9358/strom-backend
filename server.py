from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging

# Load environment variables
load_dotenv()

# Import database connections
from config.database import connect_to_mongo, close_mongo_connection
from config.redis import connect_to_redis, close_redis_connection
from config.pinecone import init_pinecone

# Import routes
from routes.auth_routes import router as auth_router
from routes.project_routes import router as project_router
from routes.crawl_routes import router as crawl_router
from routes.page_routes import router as page_router
from routes.opportunity_routes import router as opportunity_router
from routes.injection_routes import router as injection_router
from routes.issue_routes import router as issue_router
# Import database connections
from config.database import connect_to_mongo, close_mongo_connection

import logging

# Suppress passlib bcrypt version warning (before other imports)
logging.getLogger('passlib.handlers.bcrypt').setLevel(logging.ERROR)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="LinkStorm API",
    description="AI-powered internal linking system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv('CORS_ORIGINS', '*').split(','),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize connections on startup"""
    logger.info("Starting LinkStorm Backend...")
    
    # Connect to MongoDB
    await connect_to_mongo()
    
    # Connect to Redis
    try:
        await connect_to_redis()
    except Exception as e:
        logger.warning(f"Redis connection failed: {e}. Some features may not work.")
    
    # Initialize Pinecone
    try:
        init_pinecone()
    except Exception as e:
        logger.warning(f"Pinecone initialization failed: {e}. Vector search features disabled.")
    
    logger.info("LinkStorm Backend started successfully")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Close connections on shutdown"""
    logger.info("Shutting down LinkStorm Backend...")
    await close_mongo_connection()
    try:
        await close_redis_connection()
    except:
        pass
    logger.info("LinkStorm Backend shut down successfully")

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "LinkStorm API",
        "version": "1.0.0",
        "status": "running",
        "message": "AI-powered internal linking system"
    }

# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

# Include routers with /api prefix
app.include_router(auth_router, prefix="/api")
app.include_router(project_router, prefix="/api")
app.include_router(crawl_router, prefix="/api")
app.include_router(page_router, prefix="/api")
app.include_router(opportunity_router, prefix="/api")
app.include_router(injection_router, prefix="/api")
app.include_router(issue_router, prefix="/api")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "server:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )
