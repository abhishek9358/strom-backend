from config.database import get_database
from models.user import User, UserCreate, UserResponse
from models.session import Session
from utils.security import hash_password, verify_password, create_access_token, create_refresh_token, decode_token
from datetime import datetime, timedelta
from bson import ObjectId
from typing import Optional, Tuple

class AuthService:
    @property
    def db(self):
        return get_database()
    
    async def register(self, user_data: UserCreate) -> Tuple[UserResponse, str, str]:
        """Register new user"""
        # Check if email exists
        existing_user = await self.db.users.find_one({"email": user_data.email})
        if existing_user:
            raise ValueError("Email already registered")
        
        # Create user
        user = User(
            email=user_data.email,
            password_hash=hash_password(user_data.password),
            name=user_data.name,
            role="user",
            email_verified=False
        )
        
        user_dict = user.dict(by_alias=True, exclude={"id"})
        result = await self.db.users.insert_one(user_dict)
        user_id = str(result.inserted_id)
        
        # Create tokens
        access_token = create_access_token({"user_id": user_id, "email": user.email})
        refresh_token = create_refresh_token({"user_id": user_id})
        
        # Create session
        session = Session(
            user_id=user_id,
            token=access_token,
            refresh_token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(minutes=60)
        )
        await self.db.sessions.insert_one(session.dict(by_alias=True, exclude={"id"}))
        
        user_response = UserResponse(
            id=user_id,
            email=user.email,
            name=user.name,
            role=user.role,
            email_verified=user.email_verified,
            created_at=user.created_at
        )
        
        return user_response, access_token, refresh_token
    
    async def login(self, email: str, password: str) -> Tuple[UserResponse, str, str]:
        """Login user"""
        # Find user
        user_doc = await self.db.users.find_one({"email": email})
        if not user_doc:
            raise ValueError("Invalid email or password")
        
        # Verify password
        if not verify_password(password, user_doc["password_hash"]):
            raise ValueError("Invalid email or password")
        
        user_id = str(user_doc["_id"])
        
        # Create tokens
        access_token = create_access_token({"user_id": user_id, "email": email})
        refresh_token = create_refresh_token({"user_id": user_id})
        
        # Create session
        session = Session(
            user_id=user_id,
            token=access_token,
            refresh_token=refresh_token,
            expires_at=datetime.utcnow() + timedelta(minutes=60)
        )
        await self.db.sessions.insert_one(session.dict(by_alias=True, exclude={"id"}))
        
        user_response = UserResponse(
            id=user_id,
            email=user_doc["email"],
            name=user_doc["name"],
            role=user_doc["role"],
            email_verified=user_doc.get("email_verified", False),
            created_at=user_doc["created_at"]
        )
        
        return user_response, access_token, refresh_token
    
    async def get_current_user(self, token: str) -> Optional[UserResponse]:
        """Get current user from token"""
        payload = decode_token(token)
        if not payload:
            return None
        
        user_id = payload.get("user_id")
        if not user_id:
            return None
        
        user_doc = await self.db.users.find_one({"_id": ObjectId(user_id)})
        if not user_doc:
            return None
        
        return UserResponse(
            id=str(user_doc["_id"]),
            email=user_doc["email"],
            name=user_doc["name"],
            role=user_doc["role"],
            email_verified=user_doc.get("email_verified", False),
            created_at=user_doc["created_at"]
        )
    
    async def refresh_access_token(self, refresh_token: str) -> Tuple[str, str]:
        """Refresh access token"""
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise ValueError("Invalid refresh token")
        
        user_id = payload.get("user_id")
        if not user_id:
            raise ValueError("Invalid refresh token")
        
        # Create new tokens
        access_token = create_access_token({"user_id": user_id})
        new_refresh_token = create_refresh_token({"user_id": user_id})
        
        return access_token, new_refresh_token

auth_service = AuthService()
