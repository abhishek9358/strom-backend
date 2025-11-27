from pydantic_settings import BaseSettings
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    # MongoDB
    MONGO_URL: str = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
    DB_NAME: str = os.getenv('DB_NAME', 'linkstorm')
    
    # JWT
    JWT_SECRET_KEY: str = os.getenv('JWT_SECRET_KEY', 'your-super-secret-jwt-key-change-in-production-min-32-chars')
    JWT_ALGORITHM: str = os.getenv('JWT_ALGORITHM', 'HS256')
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRE_MINUTES', '60'))
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = int(os.getenv('JWT_REFRESH_TOKEN_EXPIRE_DAYS', '30'))
    
    # Redis
    REDIS_URL: str = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
    
    # Pinecone
    PINECONE_API_KEY: str = os.getenv('PINECONE_API_KEY', '')
    PINECONE_ENVIRONMENT: str = os.getenv('PINECONE_ENVIRONMENT', 'us-east-1')
    PINECONE_INDEX_NAME: str = os.getenv('PINECONE_INDEX_NAME', 'linkstorm-embeddings')
    
    # LLM
    EMERGENT_LLM_KEY: str = os.getenv('EMERGENT_LLM_KEY', '')
    
    # Stripe
    STRIPE_API_KEY: Optional[str] = os.getenv('STRIPE_API_KEY')
    STRIPE_WEBHOOK_SECRET: Optional[str] = os.getenv('STRIPE_WEBHOOK_SECRET')
    
    # Email
    SENDGRID_API_KEY: Optional[str] = os.getenv('SENDGRID_API_KEY')
    FROM_EMAIL: str = os.getenv('FROM_EMAIL', 'noreply@linkstorm.io')
    
    # App
    API_BASE_URL: str = os.getenv('API_BASE_URL', 'http://localhost:8001')
    FRONTEND_URL: str = os.getenv('FRONTEND_URL', 'http://localhost:3000')
    CORS_ORIGINS: str = os.getenv('CORS_ORIGINS', '*')
    
    class Config:
        env_file = ".env"

settings = Settings()
