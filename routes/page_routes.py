from fastapi import APIRouter, HTTPException, Depends, Query
from services.project_service import project_service
from routes.auth_routes import get_current_user
from models.user import UserResponse
from config.database import get_database
from bson import ObjectId
from typing import Optional

router = APIRouter(prefix="/projects/{project_id}/pages", tags=["Pages"])

@router.get("", response_model=list)
async def get_pages(
    project_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(20, le=100),
    sort: Optional[str] = Query("-created_at"),
    current_user: UserResponse = Depends(get_current_user)
):
    """Get pages for project"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    
    # Parse sort
    sort_field = sort.lstrip("-")
    sort_direction = -1 if sort.startswith("-") else 1
    
    # Get pages
    skip = (page - 1) * limit
    pages = await db.pages.find(
        {"project_id": project_id}
    ).sort(sort_field, sort_direction).skip(skip).limit(limit).to_list(length=limit)
    
    # Get total count
    total = await db.pages.count_documents({"project_id": project_id})
    
    return [
        {
            "id": str(p["_id"]),
            "url": p["url"],
            "title": p.get("title", ""),
            "word_count": p.get("word_count", 0),
            "click_depth": p.get("click_depth", 0),
            "http_status": p.get("http_status", 200),
            "indexable": p.get("indexable", True),
            "opportunities_in": p.get("opportunities_in", 0),
            "opportunities_out": p.get("opportunities_out", 0),
            "last_crawled_at": p.get("last_crawled_at")
        }
        for p in pages
    ]

@router.get("/{page_id}", response_model=dict)
async def get_page(
    project_id: str,
    page_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get single page"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    page = await db.pages.find_one({"_id": ObjectId(page_id), "project_id": project_id})
    
    if not page:
        raise HTTPException(status_code=404, detail="Page not found")
    
    # Get content
    content = await db.page_content.find_one({"page_id": page_id})
    
    # Get keywords
    keywords = await db.page_keywords.find({"page_id": page_id}).limit(20).to_list(length=20)
    
    return {
        "id": str(page["_id"]),
        "url": page["url"],
        "title": page.get("title", ""),
        "meta_description": page.get("meta_description", ""),
        "word_count": page.get("word_count", 0),
        "click_depth": page.get("click_depth", 0),
        "http_status": page.get("http_status", 200),
        "indexable": page.get("indexable", True),
        "noindex": page.get("noindex", False),
        "nofollow": page.get("nofollow", False),
        "content": content.get("cleaned_text", "")[:1000] if content else "",
        "keywords": [kw["keyword"] for kw in keywords],
        "last_crawled_at": page.get("last_crawled_at")
    }
