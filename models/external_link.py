from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class ExternalLink(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    source_page_id: str
    target_url: str
    target_domain: str
    anchor_text: str
    link_type: str = "text"
    rel_attribute: str = "follow"
    http_status: int = 200
    last_checked_at: Optional[datetime] = None
    first_seen_at: datetime = Field(default_factory=datetime.utcnow)
    last_seen_at: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
