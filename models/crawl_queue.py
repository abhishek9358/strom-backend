from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class CrawlQueue(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    crawl_history_id: str
    url: str
    url_hash: str
    priority: int = 10
    status: str = "pending"
    retry_count: int = 0
    max_retries: int = 3
    last_attempt_at: Optional[datetime] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
