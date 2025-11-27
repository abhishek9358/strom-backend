from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

class AnchorText(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    anchor_text: str
    internal_link_count: int = 0
    external_link_count: int = 0
    total_count: int = 0
    link_ids: List[str] = []
    first_used_at: datetime = Field(default_factory=datetime.utcnow)
    last_used_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
