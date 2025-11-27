from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class Notification(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: str
    project_id: Optional[str] = None
    type: str = "info"
    category: str = "system"
    title: str
    message: str
    link: Optional[str] = None
    read: bool = False
    read_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
