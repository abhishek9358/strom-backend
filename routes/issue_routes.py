from fastapi import APIRouter, HTTPException, Depends
from services.project_service import project_service
from services.issue_detector_service import issue_detector_service
from routes.auth_routes import get_current_user
from models.user import UserResponse
from config.database import get_database
from bson import ObjectId

router = APIRouter(prefix="/projects/{project_id}/issues", tags=["Issues"])

@router.get("", response_model=list)
async def get_issues(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get issues for project"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    issues = await db.issues.find({"project_id": project_id}).sort("created_at", -1).to_list(length=100)
    
    return [
        {
            "id": str(i["_id"]),
            "issue_type": i["issue_type"],
            "severity": i["severity"],
            "title": i["title"],
            "description": i["description"],
            "affected_count": i["affected_count"],
            "status": i["status"],
            "detected_at": i["detected_at"]
        }
        for i in issues
    ]

@router.post("/scan", response_model=dict)
async def scan_issues(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Scan for issues"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    count = await issue_detector_service.scan_for_issues(project_id)
    return {"message": f"Scan completed. Found {count} issue types.", "count": count}

@router.patch("/{issue_id}", response_model=dict)
async def resolve_issue(
    project_id: str,
    issue_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Resolve an issue"""
    # Verify project ownership
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    
    db = get_database()
    from datetime import datetime
    result = await db.issues.update_one(
        {"_id": ObjectId(issue_id), "project_id": project_id},
        {"$set": {"status": "resolved", "resolved_at": datetime.utcnow()}}
    )
    
    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Issue not found")
    
    return {"message": "Issue resolved"}
