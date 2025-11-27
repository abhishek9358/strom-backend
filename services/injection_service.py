from config.database import get_database
from bson import ObjectId
from typing import List, Dict, Any
from datetime import datetime

class InjectionService:
    @property
    def db(self):
        return get_database()
    
    async def get_links_for_snippet(self, project_id: str, page_url: str) -> List[Dict[str, Any]]:
        """Get accepted links for a specific page (for JS snippet)"""
        # Find page by URL
        page = await self.db.pages.find_one({
            "project_id": project_id,
            "url": page_url
        })
        
        if not page:
            return []
        
        page_id = str(page["_id"])
        
        # Find accepted opportunities for this page
        opportunities = await self.db.link_opportunities.find({
            "project_id": project_id,
            "source_page_id": page_id,
            "status": "accepted"
        }).to_list(length=100)
        
        links = []
        for opp in opportunities:
            links.append({
                "anchor_text": opp["anchor_text"],
                "target_url": opp["target_page_url"],
                "position": opp.get("anchor_position", 0)
            })
        
        return links
    
    async def track_injection(self, project_id: str, page_url: str, links_injected: int):
        """Track link injection event"""
        # Find page
        page = await self.db.pages.find_one({
            "project_id": project_id,
            "url": page_url
        })
        
        if not page:
            return
        
        page_id = str(page["_id"])
        
        # Update implemented links injection count
        await self.db.implemented_links.update_many(
            {"source_page_id": page_id},
            {"$inc": {"injection_count": 1}, "$set": {"last_checked_at": datetime.utcnow()}}
        )
    
    async def accept_opportunity(self, opportunity_id: str, user_id: str) -> bool:
        """Accept an opportunity"""
        result = await self.db.link_opportunities.update_one(
            {"_id": ObjectId(opportunity_id)},
            {"$set": {
                "status": "accepted",
                "accepted_by_user_id": user_id,
                "accepted_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }}
        )
        
        return result.modified_count > 0
    
    async def reject_opportunity(self, opportunity_id: str, reason: str = None) -> bool:
        """Reject an opportunity"""
        result = await self.db.link_opportunities.update_one(
            {"_id": ObjectId(opportunity_id)},
            {"$set": {
                "status": "rejected",
                "rejection_reason": reason,
                "updated_at": datetime.utcnow()
            }}
        )
        
        return result.modified_count > 0
    
    async def mark_implemented(self, opportunity_id: str, method: str = "snippet") -> bool:
        """Mark opportunity as implemented"""
        # Update opportunity
        result = await self.db.link_opportunities.update_one(
            {"_id": ObjectId(opportunity_id)},
            {"$set": {
                "status": "implemented",
                "implemented_at": datetime.utcnow(),
                "implementation_method": method,
                "updated_at": datetime.utcnow()
            }}
        )
        
        if result.modified_count == 0:
            return False
        
        # Create implemented link record
        opp = await self.db.link_opportunities.find_one({"_id": ObjectId(opportunity_id)})
        if opp:
            await self.db.implemented_links.insert_one({
                "opportunity_id": opportunity_id,
                "project_id": opp["project_id"],
                "source_page_id": opp["source_page_id"],
                "target_page_id": opp["target_page_id"],
                "implementation_method": method,
                "implemented_at": datetime.utcnow(),
                "is_active": True,
                "injection_count": 0,
                "created_at": datetime.utcnow()
            })
        
        return True

injection_service = InjectionService()
