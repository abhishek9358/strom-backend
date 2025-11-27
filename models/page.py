from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from bson import ObjectId

class Page(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    project_id: str
    url: str
    url_hash: str
    title: Optional[str] = None
    meta_description: Optional[str] = None
    canonical_url: Optional[str] = None
    content_hash: Optional[str] = None
    word_count: int = 0
    indexable: bool = True
    is_canonical: bool = True
    noindex: bool = False
    nofollow: bool = False
    http_status: int = 200
    click_depth: int = 0
    last_crawled_at: Optional[datetime] = None
    internal_links_count: int = 0
    external_links_count: int = 0
    opportunities_in: int = 0
    opportunities_out: int = 0
    excluded: bool = False
    has_issues: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class PageCreate(BaseModel):
    project_id: str
    url: str
    url_hash: str

class PageUpdate(BaseModel):
    title: Optional[str] = None
    content_hash: Optional[str] = None
    word_count: Optional[int] = None
    http_status: Optional[int] = None
    click_depth: Optional[int] = None
