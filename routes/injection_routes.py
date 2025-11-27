from fastapi import APIRouter, HTTPException, Query
from services.injection_service import injection_service
from pydantic import BaseModel

router = APIRouter(prefix="/inject", tags=["Injection"])

@router.get("/links/{project_id}", response_model=dict)
async def get_links_for_snippet(
    project_id: str,
    page: str = Query(..., description="Page URL to get links for")
):
    """Get links for JavaScript snippet (public endpoint)"""
    links = await injection_service.get_links_for_snippet(project_id, page)
    return {"links": links}

class TrackInjectionRequest(BaseModel):
    projectId: str
    pageUrl: str
    linksInjected: int

@router.post("/track", response_model=dict)
async def track_injection(data: TrackInjectionRequest):
    """Track link injection event (public endpoint)"""
    await injection_service.track_injection(
        data.projectId,
        data.pageUrl,
        data.linksInjected
    )
    return {"message": "Tracked"}
