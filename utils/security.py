from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
import os
import hashlib
import base64

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-this-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_DAYS = 7




# def hash_password(password: str) -> str:
#     """
#     Hash password, handling lengths > 72 bytes for bcrypt compatibility
#     """
#     # Pre-hash if password is too long for bcrypt (72 byte limit)
#     password_bytes = password.encode('utf-8')
#     if len(password_bytes) > 72:
#         # Pre-hash with SHA256 and encode to base64
#         password = base64.b64encode(
#             hashlib.sha256(password_bytes).digest()
#         ).decode('ascii')
    
#     return pwd_context.hash(password)


# def verify_password(plain_password: str, hashed_password: str) -> bool:
#     """
#     Verify password, handling lengths > 72 bytes for bcrypt compatibility
#     """
#     # Apply same pre-hash logic as hash_password
#     plain_password_bytes = plain_password.encode('utf-8')
#     if len(plain_password_bytes) > 72:
#         plain_password = base64.b64encode(
#             hashlib.sha256(plain_password_bytes).digest()
#         ).decode('ascii')
    
#     return pwd_context.verify(plain_password, hashed_password)

def _bcrypt_safe_transform(password: str) -> str:
    """Return a string safe for bcrypt: if password (utf-8 bytes) >72, return base64(sha256(password))."""
    if password is None:
        return ""
    password_bytes = password.encode("utf-8") if isinstance(password, str) else bytes(password)
    if len(password_bytes) > 72:
        # deterministic pre-hash to preserve entropy and comparability
        return base64.b64encode(hashlib.sha256(password_bytes).digest()).decode("ascii")
    return password

def hash_password(password: str) -> str:
    p = _bcrypt_safe_transform(password)
    try:
        return pwd_context.hash(p)
    except ValueError:
        # fallback: force pre-hash if bcrypt complains (defensive)
        p = base64.b64encode(hashlib.sha256((password or "").encode("utf-8")).digest()).decode("ascii")
        return pwd_context.hash(p)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    p = _bcrypt_safe_transform(plain_password)
    try:
        return pwd_context.verify(p, hashed_password)
    except ValueError:
        # fallback: try verification against pre-hashed form
        p = base64.b64encode(hashlib.sha256((plain_password or "").encode("utf-8")).digest()).decode("ascii")
        return pwd_context.verify(p, hashed_password)



def hash_string(text: str) -> str:
    """
    Create a SHA256 hash of a string (for non-password hashing like URLs, IDs, etc.)
    """
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def hash_content(content: str) -> str:
    """
    Create a SHA256 hash of content (alias for hash_string for content fingerprinting)
    """
    return hashlib.sha256(content.encode('utf-8')).hexdigest()


def create_access_token(data: Dict) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire, "type": "access"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: Dict) -> str:
    """Create JWT refresh token"""
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[Dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None