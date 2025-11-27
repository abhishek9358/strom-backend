from fastapi import APIRouter, HTTPException, Depends, Query
from services.project_service import project_service
from services.injection_service import injection_service
from routes.auth_routes import get_current_user
from models.user import UserResponse
from config.database import get_database
from config.redis import get_redis
from bson import ObjectId
import json
from typing import Optional

router = APIRouter(prefix="/projects/{project_id}/opportunities", tags=["Opportunities"])

@router.get("", response_model=list)
async def get_opportunities(
    project_id: str,
    status: Optional[str] = Query(None),
    algorithm: Optional[str] = Query(None),
    confidence_min: Optional[float] = Query(None),
    limit: int = Query(50, le=200),
    current_user: UserResponse = Depends(get_current_user)
):
    """Get opportunities for project"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    
    # Build filter
    filter_query = {"project_id": project_id}
    if status:
        filter_query["status"] = status
    if algorithm:
        filter_query["algorithm_type"] = algorithm
    if confidence_min:
        filter_query["confidence_score"] = {"$gte": confidence_min}
    
    opportunities = await db.link_opportunities.find(filter_query).sort(
        "confidence_score", -1
    ).limit(limit).to_list(length=limit)
    
    return [
        {
            "id": str(o["_id"]),
            "source_page_url": o["source_page_url"],
            "source_page_title": o["source_page_title"],
            "target_page_url": o["target_page_url"],
            "target_page_title": o["target_page_title"],
            "anchor_text": o["anchor_text"],
            "algorithm_type": o["algorithm_type"],
            "confidence_score": o["confidence_score"],
            "status": o["status"],
            "created_at": o["created_at"]
        }
        for o in opportunities
    ]

@router.post("/generate", response_model=dict)
async def generate_opportunities(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Generate opportunities for project"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    # Add to Redis queue
    redis_client = get_redis()
    await redis_client.lpush(
        "opportunity:queue",
        json.dumps({"project_id": project_id})
    )
    
    return {"message": "Opportunity generation started", "status": "queued"}

@router.get("/{opportunity_id}", response_model=dict)
async def get_opportunity(
    project_id: str,
    opportunity_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get single opportunity"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    opp = await db.link_opportunities.find_one({"_id": ObjectId(opportunity_id), "project_id": project_id})
    
    if not opp:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return {
        "id": str(opp["_id"]),
        "source_page_url": opp["source_page_url"],
        "source_page_title": opp["source_page_title"],
        "target_page_url": opp["target_page_url"],
        "target_page_title": opp["target_page_title"],
        "anchor_text": opp["anchor_text"],
        "context": opp.get("context", ""),
        "algorithm_type": opp["algorithm_type"],
        "confidence_score": opp["confidence_score"],
        "similarity_score": opp.get("similarity_score"),
        "status": opp["status"],
        "source_gsc_clicks": opp.get("source_gsc_clicks", 0),
        "target_gsc_clicks": opp.get("target_gsc_clicks", 0),
        "created_at": opp["created_at"]
    }

@router.post("/{opportunity_id}/accept", response_model=dict)
async def accept_opportunity(
    project_id: str,
    opportunity_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Accept an opportunity"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    success = await injection_service.accept_opportunity(opportunity_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return {"message": "Opportunity accepted", "status": "accepted"}

@router.post("/{opportunity_id}/reject", response_model=dict)
async def reject_opportunity(
    project_id: str,
    opportunity_id: str,
    reason: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_user)
):
    """Reject an opportunity"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    success = await injection_service.reject_opportunity(opportunity_id, reason)
    if not success:
        raise HTTPException(status_code=404, detail="Opportunity not found")
    
    return {"message": "Opportunity rejected", "status": "rejected"}

@router.post("/bulk-accept", response_model=dict)
async def bulk_accept_opportunities(
    project_id: str,
    opportunity_ids: list,
    current_user: UserResponse = Depends(get_current_user)
):
    """Accept multiple opportunities"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    accepted = 0
    for opp_id in opportunity_ids:
        success = await injection_service.accept_opportunity(opp_id, current_user.id)
        if success:
            accepted += 1
    
    return {"message": f"Accepted {accepted} opportunities", "count": accepted}
