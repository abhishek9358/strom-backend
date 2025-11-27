from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class ImplementedLink(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    opportunity_id: str
    project_id: str
    source_page_id: str
    target_page_id: str
    implementation_method: str
    snippet_version: Optional[str] = None
    implemented_at: datetime = Field(default_factory=datetime.utcnow)
    verified_at: Optional[datetime] = None
    last_checked_at: Optional[datetime] = None
    is_active: bool = True
    injection_count: int = 0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
