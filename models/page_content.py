from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId

class Heading(BaseModel):
    level: int
    text: str

class Image(BaseModel):
    src: str
    alt: Optional[str] = None

class PageContent(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    page_id: str
    project_id: str
    cleaned_text: str
    raw_html: Optional[str] = None
    headings: List[Heading] = []
    metadata: Dict[str, Any] = {}
    images: List[Image] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}
