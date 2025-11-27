from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
from bson import ObjectId

class GSCQuery(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    page_id: str
    project_id: str
    date: date
    query: str
    clicks: int = 0
    impressions: int = 0
    ctr: float = 0.0
    avg_position: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
