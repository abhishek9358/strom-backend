from config.database import get_database
from bson import ObjectId
from typing import List, Dict, Any
from datetime import datetime

class IssueDetectorService:
    @property
    def db(self):
        return get_database()
    
    async def scan_for_issues(self, project_id: str) -> int:
        """Scan project for all issues"""
        issues_found = 0
        
        issues_found += await self.detect_broken_links(project_id)
        issues_found += await self.detect_orphan_pages(project_id)
        issues_found += await self.detect_dead_end_pages(project_id)
        issues_found += await self.detect_deep_pages(project_id)
        
        return issues_found
    
    async def detect_broken_links(self, project_id: str) -> int:
        """Detect broken internal links"""
        broken_links = await self.db.internal_links.find({
            "project_id": project_id,
            "is_broken": True
        }).to_list(length=1000)
        
        if not broken_links:
            return 0
        
        # Create or update issue
        issue = await self.db.issues.find_one({
            "project_id": project_id,
            "issue_type": "broken_link",
            "status": "open"
        })
        
        if issue:
            # Update existing issue
            await self.db.issues.update_one(
                {"_id": issue["_id"]},
                {"$set": {
                    "affected_count": len(broken_links),
                    "updated_at": datetime.utcnow()
                }}
            )
        else:
            # Create new issue
            issue_data = {
                "project_id": project_id,
                "issue_type": "broken_link",
                "severity": "critical",
                "title": f"{len(broken_links)} Broken Internal Links Found",
                "description": f"Found {len(broken_links)} internal links returning 404 errors",
                "affected_count": len(broken_links),
                "status": "open",
                "detected_at": datetime.utcnow(),
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            result = await self.db.issues.insert_one(issue_data)
            issue_id = str(result.inserted_id)
            
            # Create issue details
            for link in broken_links[:50]:  # Limit to 50 details
                await self.db.issue_details.insert_one({
                    "issue_id": issue_id,
                    "project_id": project_id,
                    "page_id": link["source_page_id"],
                    "link_id": str(link["_id"]),
                    "detail_data": {
                        "source_url": link["source_page_url"],
                        "target_url": link["target_page_url"],
                        "http_status": link["http_status"],
                        "anchor_text": link["anchor_text"],
                        "suggested_fix": "Remove link or update target URL"
                    },
                    "created_at": datetime.utcnow()
                })
        
        return 1 if len(broken_links) > 0 else 0
    
    async def detect_orphan_pages(self, project_id: str) -> int:
        """Detect orphan pages (no inbound links)"""
        # Get all pages
        all_pages = await self.db.pages.find({"project_id": project_id}).to_list(length=1000)
        
        orphans = []
        for page in all_pages:
            page_id = str(page["_id"])
            
            # Skip homepage (click_depth == 0)
            if page.get("click_depth", 0) == 0:
                continue
            
            # Check if has inbound links
            inbound_count = await self.db.internal_links.count_documents({
                "project_id": project_id,
                "target_page_id": page_id
            })
            
            if inbound_count == 0:
                orphans.append(page)
        
        if not orphans:
            return 0
        
        # Create issue
        issue_data = {
            "project_id": project_id,
            "issue_type": "orphan_page",
            "severity": "warning",
            "title": f"{len(orphans)} Orphan Pages Found",
            "description": f"Found {len(orphans)} pages with no inbound links",
            "affected_count": len(orphans),
            "status": "open",
            "detected_at": datetime.utcnow(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        await self.db.issues.insert_one(issue_data)
        
        return 1
    
    async def detect_dead_end_pages(self, project_id: str) -> int:
        """Detect dead-end pages (no outbound links)"""
        all_pages = await self.db.pages.find({"project_id": project_id}).to_list(length=1000)
        
        dead_ends = []
        for page in all_pages:
            page_id = str(page["_id"])
            
            # Check if has outbound links
            outbound_count = await self.db.internal_links.count_documents({
                "project_id": project_id,
                "source_page_id": page_id
            })
            
            if outbound_count == 0:
                dead_ends.append(page)
        
        if not dead_ends:
            return 0
        
        issue_data = {
            "project_id": project_id,
            "issue_type": "dead_end_page",
            "severity": "info",
            "title": f"{len(dead_ends)} Dead-End Pages Found",
            "description": f"Found {len(dead_ends)} pages with no outbound links",
            "affected_count": len(dead_ends),
            "status": "open",
            "detected_at": datetime.utcnow(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        await self.db.issues.insert_one(issue_data)
        
        return 1
    
    async def detect_deep_pages(self, project_id: str) -> int:
        """Detect pages with click depth > 3"""
        deep_pages = await self.db.pages.find({
            "project_id": project_id,
            "click_depth": {"$gt": 3}
        }).to_list(length=1000)
        
        if not deep_pages:
            return 0
        
        issue_data = {
            "project_id": project_id,
            "issue_type": "deep_page",
            "severity": "warning",
            "title": f"{len(deep_pages)} Deep Pages Found",
            "description": f"Found {len(deep_pages)} pages with click depth > 3",
            "affected_count": len(deep_pages),
            "status": "open",
            "detected_at": datetime.utcnow(),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        await self.db.issues.insert_one(issue_data)
        
        return 1

issue_detector_service = IssueDetectorService()
