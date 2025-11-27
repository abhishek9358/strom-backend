from fastapi import APIRouter, HTTPException, Depends
from models.project import ProjectCreate, ProjectUpdate, ProjectResponse
from services.project_service import project_service
from routes.auth_routes import get_current_user
from models.user import UserResponse
from typing import List

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("", response_model=ProjectResponse, status_code=201)
async def create_project(
    project_data: ProjectCreate,
    current_user: UserResponse = Depends(get_current_user)
):
    """Create new project"""
    try:
        project = await project_service.create_project(current_user.id, project_data)
        return project
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("", response_model=List[ProjectResponse])
async def get_projects(current_user: UserResponse = Depends(get_current_user)):
    """Get all projects for current user"""
    projects = await project_service.get_projects(current_user.id)
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get project by ID"""
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.patch("/{project_id}", response_model=ProjectResponse)
async def update_project(
    project_id: str,
    updates: ProjectUpdate,
    current_user: UserResponse = Depends(get_current_user)
):
    """Update project"""
    project = await project_service.update_project(project_id, current_user.id, updates)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.delete("/{project_id}", status_code=204)
async def delete_project(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Delete project"""
    success = await project_service.delete_project(project_id, current_user.id)
    if not success:
        raise HTTPException(status_code=404, detail="Project not found")
    return None

@router.get("/{project_id}/stats", response_model=dict)
async def get_project_stats(
    project_id: str,
    current_user: UserResponse = Depends(get_current_user)
):
    """Get project statistics"""
    project = await project_service.get_project(project_id, current_user.id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return {"stats": project.stats}
