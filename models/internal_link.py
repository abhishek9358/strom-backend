from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from bson import ObjectId

class InternalLink(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    source_page_id: str
    source_page_url: str
    target_page_id: str
    target_page_url: str
    anchor_text: str
    link_type: str = "text"
    rel_attribute: str = "follow"
    position_in_content: int = 0
    http_status: int = 200
    is_broken: bool = False
    is_redirect: bool = False
    redirect_chain: List[str] = []
    is_linkstorm_added: bool = False
    first_seen_at: datetime = Field(default_factory=datetime.utcnow)
    last_seen_at: datetime = Field(default_factory=datetime.utcnow)
    gsc_clicks: int = 0
    gsc_impressions: int = 0
    gsc_ctr: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
