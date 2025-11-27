from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class LinkOpportunity(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    source_page_id: str
    source_page_url: str
    source_page_title: str
    target_page_id: str
    target_page_url: str
    target_page_title: str
    anchor_text: str
    anchor_position: int = 0
    context: str = ""
    algorithm_type: str
    confidence_score: float = 0.0
    similarity_score: Optional[float] = None
    source_click_depth: int = 0
    target_click_depth: int = 0
    source_word_count: int = 0
    target_word_count: int = 0
    source_gsc_clicks: int = 0
    source_gsc_impressions: int = 0
    source_gsc_position: float = 0.0
    target_gsc_clicks: int = 0
    target_gsc_impressions: int = 0
    target_gsc_position: float = 0.0
    status: str = "pending"
    rejection_reason: Optional[str] = None
    accepted_by_user_id: Optional[str] = None
    accepted_at: Optional[datetime] = None
    implemented_at: Optional[datetime] = None
    implementation_method: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class LinkOpportunityCreate(BaseModel):
    project_id: str
    source_page_id: str
    target_page_id: str
    anchor_text: str
    algorithm_type: str
    confidence_score: float
