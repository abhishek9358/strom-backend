from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
from bson import ObjectId

class IssueDetail(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    issue_id: str
    project_id: str
    page_id: Optional[str] = None
    link_id: Optional[str] = None
    detail_data: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
