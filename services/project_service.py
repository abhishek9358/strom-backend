from config.database import get_database
from models.project import Project, ProjectCreate, ProjectUpdate, ProjectResponse, ProjectStats
from utils.url_utils import normalize_url, get_domain
from datetime import datetime
from bson import ObjectId
from typing import List, Optional
import asyncio

class ProjectService:
    @property
    def db(self):
        return get_database()
    
    async def create_project(self, user_id: str, project_data: ProjectCreate) -> ProjectResponse:
        """Create new project"""
        # Normalize domain
        domain = get_domain(f"https://{project_data.domain}" if not project_data.domain.startswith('http') else project_data.domain)
        full_url = f"https://{domain}"
        
        # Check if project with domain already exists for user
        existing = await self.db.projects.find_one({"user_id": user_id, "domain": domain})
        if existing:
            raise ValueError("Project with this domain already exists")
        
        # Create project
        project = Project(
            user_id=user_id,
            name=project_data.name,
            domain=domain,
            full_url=full_url,
            platform=project_data.platform or "generic",
            status="active"
        )
        
        project_dict = project.dict(by_alias=True, exclude={"id"})
        result = await self.db.projects.insert_one(project_dict)
        project_id = str(result.inserted_id)
        
        # Trigger crawl job (add to Redis queue)
        from services.crawler_service import crawler_service
        await crawler_service.start_crawl(project_id)
        
        return ProjectResponse(
            id=project_id,
            user_id=user_id,
            name=project.name,
            domain=project.domain,
            full_url=project.full_url,
            platform=project.platform,
            status=project.status,
            stats=project.stats,
            created_at=project.created_at,
            updated_at=project.updated_at
        )
    
    async def get_project(self, project_id: str, user_id: str) -> Optional[ProjectResponse]:
        """Get project by ID"""
        project_doc = await self.db.projects.find_one({
            "_id": ObjectId(project_id),
            "user_id": user_id
        })
        
        if not project_doc:
            return None
        
        return ProjectResponse(
            id=str(project_doc["_id"]),
            user_id=project_doc["user_id"],
            name=project_doc["name"],
            domain=project_doc["domain"],
            full_url=project_doc["full_url"],
            platform=project_doc["platform"],
            status=project_doc["status"],
            stats=ProjectStats(**project_doc.get("stats", {})),
            created_at=project_doc["created_at"],
            updated_at=project_doc["updated_at"]
        )
    
    async def get_projects(self, user_id: str) -> List[ProjectResponse]:
        """Get all projects for user"""
        cursor = self.db.projects.find({"user_id": user_id}).sort("created_at", -1)
        projects = await cursor.to_list(length=100)
        
        return [
            ProjectResponse(
                id=str(p["_id"]),
                user_id=p["user_id"],
                name=p["name"],
                domain=p["domain"],
                full_url=p["full_url"],
                platform=p["platform"],
                status=p["status"],
                stats=ProjectStats(**p.get("stats", {})),
                created_at=p["created_at"],
                updated_at=p["updated_at"]
            )
            for p in projects
        ]
    
    async def update_project(self, project_id: str, user_id: str, updates: ProjectUpdate) -> Optional[ProjectResponse]:
        """Update project"""
        update_data = {k: v for k, v in updates.dict(exclude_unset=True).items() if v is not None}
        if not update_data:
            return await self.get_project(project_id, user_id)
        
        update_data["updated_at"] = datetime.utcnow()
        
        result = await self.db.projects.update_one(
            {"_id": ObjectId(project_id), "user_id": user_id},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            return None
        
        return await self.get_project(project_id, user_id)
    
    async def delete_project(self, project_id: str, user_id: str) -> bool:
        """Delete project and all related data"""
        # Verify ownership
        project = await self.db.projects.find_one({"_id": ObjectId(project_id), "user_id": user_id})
        if not project:
            return False
        
        # Delete all related data
        await asyncio.gather(
            self.db.pages.delete_many({"project_id": project_id}),
            self.db.page_content.delete_many({"project_id": project_id}),
            self.db.page_keywords.delete_many({"project_id": project_id}),
            self.db.link_opportunities.delete_many({"project_id": project_id}),
            self.db.implemented_links.delete_many({"project_id": project_id}),
            self.db.internal_links.delete_many({"project_id": project_id}),
            self.db.external_links.delete_many({"project_id": project_id}),
            self.db.anchor_texts.delete_many({"project_id": project_id}),
            self.db.issues.delete_many({"project_id": project_id}),
            self.db.crawl_history.delete_many({"project_id": project_id}),
            self.db.gsc_metrics.delete_many({"project_id": project_id}),
            self.db.gsc_queries.delete_many({"project_id": project_id}),
            self.db.usage_tracking.delete_many({"project_id": project_id}),
        )
        
        # Delete project
        await self.db.projects.delete_one({"_id": ObjectId(project_id)})
        
        # Delete vectors from Pinecone
        from config.pinecone import get_pinecone_index
        index = get_pinecone_index()
        if index:
            try:
                index.delete(filter={"projectId": project_id})
            except Exception as e:
                print(f"Error deleting vectors from Pinecone: {e}")
        
        return True
    
    async def update_stats(self, project_id: str) -> None:
        """Update project statistics"""
        stats = ProjectStats()
        
        # Count pages
        stats.total_pages = await self.db.pages.count_documents({"project_id": project_id})
        
        # Count links
        stats.total_links = await self.db.internal_links.count_documents({"project_id": project_id})
        
        # Count opportunities
        stats.total_opportunities = await self.db.link_opportunities.count_documents({"project_id": project_id})
        stats.opportunities_accepted = await self.db.link_opportunities.count_documents({
            "project_id": project_id,
            "status": "accepted"
        })
        stats.opportunities_implemented = await self.db.link_opportunities.count_documents({
            "project_id": project_id,
            "status": "implemented"
        })
        
        # Count issues
        stats.total_issues = await self.db.issues.count_documents({
            "project_id": project_id,
            "status": "open"
        })
        
        # Last crawl
        last_crawl = await self.db.crawl_history.find_one(
            {"project_id": project_id, "status": "completed"},
            sort=[("completed_at", -1)]
        )
        if last_crawl:
            stats.last_crawl_at = last_crawl.get("completed_at")
        
        # Update project
        await self.db.projects.update_one(
            {"_id": ObjectId(project_id)},
            {"$set": {"stats": stats.dict(), "updated_at": datetime.utcnow()}}
        )

project_service = ProjectService()
