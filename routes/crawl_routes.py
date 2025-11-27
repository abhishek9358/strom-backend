from fastapi import APIRouter, HTTPException, Depends
from services.crawler_service import crawler_service
from services.project_service import project_service
from routes.auth_routes import get_current_user
from models.user import UserResponse
from config.database import get_database
from bson import ObjectId

router = APIRouter(prefix="/projects/{project_id}/crawl", tags=["Crawling"])

@router.post("/start", response_model=dict)
async def start_crawl(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Start crawl for project"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    crawl_id = await crawler_service.start_crawl(project_id)
    return {"crawl_id": crawl_id, "status": "queued"}

@router.get("/status", response_model=dict)
async def get_crawl_status(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get current crawl status"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    latest_crawl = await db.crawl_history.find_one(
        {"project_id": project_id},
        sort=[("created_at", -1)]
    )
    
    if not latest_crawl:
        return {"status": "no_crawl"}
    
    return {
        "crawl_id": str(latest_crawl["_id"]),
        "status": latest_crawl["status"],
        "pages_discovered": latest_crawl.get("pages_discovered", 0),
        "pages_crawled": latest_crawl.get("pages_crawled", 0),
        "started_at": latest_crawl.get("started_at"),
        "completed_at": latest_crawl.get("completed_at")
    }

@router.get("/history", response_model=list)
async def get_crawl_history(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get crawl history"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    crawls = await db.crawl_history.find(
        {"project_id": project_id}
    ).sort("created_at", -1).limit(20).to_list(length=20)
    
    return [
        {
            "crawl_id": str(c["_id"]),
            "status": c["status"],
            "pages_crawled": c.get("pages_crawled", 0),
            "duration_seconds": c.get("duration_seconds", 0),
            "started_at": c.get("started_at"),
            "completed_at": c.get("completed_at")
        }
        for c in crawls
    ]
