from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from bson import ObjectId

class PageKeyword(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    page_id: str
    project_id: str
    keyword: str
    keyword_type: str = "noun_phrase"
    frequency: int = 1
    relevance_score: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
