from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

class CrawlHistory(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    crawl_type: str = "full"
    status: str = "queued"
    pages_discovered: int = 0
    pages_crawled: int = 0
    pages_updated: int = 0
    pages_added: int = 0
    pages_deleted: int = 0
    duration_seconds: int = 0
    pages_per_second: float = 0.0
    error_count: int = 0
    error_log: List[str] = []
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
