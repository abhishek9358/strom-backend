from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Dict, Any, List
from datetime import datetime
from bson import ObjectId

class ProjectSettings(BaseModel):
    max_pages: int = 1000
    crawl_depth: int = 10
    crawl_frequency: str = "daily"
    follow_external: bool = False
    respect_robots: bool = True
    javascript_rendering: bool = False
    include_patterns: List[str] = []
    exclude_patterns: List[str] = ["/admin/*", "/wp-admin/*"]

class ProjectStats(BaseModel):
    total_pages: int = 0
    total_links: int = 0
    total_opportunities: int = 0
    opportunities_accepted: int = 0
    opportunities_implemented: int = 0
    total_issues: int = 0
    last_crawl_at: Optional[datetime] = None

class Project(BaseModel):
    id: Optional[str] = Field(alias="_id", default=None)
    user_id: str
    name: str
    domain: str
    full_url: str
    platform: str = "generic"
    platform_version: Optional[str] = None
    status: str = "active"
    settings: ProjectSettings = Field(default_factory=ProjectSettings)
    stats: ProjectStats = Field(default_factory=ProjectStats)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {ObjectId: str}

class ProjectCreate(BaseModel):
    name: str
    domain: str
    platform: Optional[str] = "generic"

class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    settings: Optional[ProjectSettings] = None

class ProjectResponse(BaseModel):
    id: str
    user_id: str
    name: str
    domain: str
    full_url: str
    platform: str
    status: str
    stats: ProjectStats
    created_at: datetime
    updated_at: datetime
