from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from bson import ObjectId

class UsageTracking(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    user_id: str
    date: date
    pages_crawled: int = 0
    credits_used: int = 0
    api_calls: int = 0
    opportunities_generated: int = 0
    links_implemented: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
