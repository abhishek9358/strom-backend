from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class GSCIntegration(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    access_token: str
    refresh_token: str
    token_expires_at: datetime
    site_url: str
    last_sync_at: Optional[datetime] = None
    sync_status: str = "success"
    error_message: Optional[str] = None
    sync_enabled: bool = True
    sync_frequency: str = "daily"
    date_range: int = 28
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
