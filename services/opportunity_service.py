from config.database import get_database
from services.ai_service import ai_service
from models.link_opportunity import LinkOpportunity
from datetime import datetime
from bson import ObjectId
from typing import List, Dict, Any
import random

class OpportunityService:
    @property
    def db(self):
        return get_database()
    
    async def generate_opportunities(self, project_id: str) -> int:
        """Generate all opportunities for project"""
        opportunities_created = 0
        
        # Run all 3 algorithms
        print(f"Running semantic similarity algorithm for project {project_id}")
        count1 = await self.semantic_similarity_algorithm(project_id)
        opportunities_created += count1
        
        print(f"Running content matching algorithm for project {project_id}")
        count2 = await self.content_matching_algorithm(project_id)
        opportunities_created += count2
        
        print(f"Running GSC terms algorithm for project {project_id}")
        count3 = await self.gsc_terms_algorithm(project_id)
        opportunities_created += count3
        
        # Update project stats
        from services.project_service import project_service
        await project_service.update_stats(project_id)
        
        return opportunities_created
    
    async def semantic_similarity_algorithm(self, project_id: str) -> int:
        """Algorithm 1: Semantic Similarity using Pinecone"""
        count = 0
        
        # Get all pages with embeddings
        pages = await self.db.pages.find({"project_id": project_id}).to_list(length=1000)
        
        for source_page in pages:
            source_page_id = str(source_page["_id"])
            
            # Find similar pages
            similar_pages = await ai_service.find_similar_pages(source_page_id, project_id, top_k=10)
            
            for similar in similar_pages:
                # Only create if similarity > 0.65
                if similar["score"] < 0.65:
                    continue
                
                target_page_id = similar["page_id"]
                target_page = await self.db.pages.find_one({"_id": ObjectId(target_page_id)})
                if not target_page:
                    continue
                
                # Check if opportunity already exists
                existing = await self.db.link_opportunities.find_one({
                    "project_id": project_id,
                    "source_page_id": source_page_id,
                    "target_page_id": target_page_id
                })
                if existing:
                    continue
                
                # Get mock GSC data
                gsc_data = await self._get_mock_gsc_data(source_page_id, target_page_id)
                
                # Create opportunity
                opportunity = LinkOpportunity(
                    project_id=project_id,
                    source_page_id=source_page_id,
                    source_page_url=source_page["url"],
                    source_page_title=source_page.get("title", ""),
                    target_page_id=target_page_id,
                    target_page_url=target_page["url"],
                    target_page_title=target_page.get("title", ""),
                    anchor_text=target_page.get("title", "click here"),
                    algorithm_type="semantic",
                    confidence_score=similar["score"],
                    similarity_score=similar["score"],
                    source_click_depth=source_page.get("click_depth", 0),
                    target_click_depth=target_page.get("click_depth", 0),
                    source_word_count=source_page.get("word_count", 0),
                    target_word_count=target_page.get("word_count", 0),
                    **gsc_data
                )
                
                await self.db.link_opportunities.insert_one(opportunity.dict(by_alias=True, exclude={"id"}))
                count += 1
        
        return count
    
    async def content_matching_algorithm(self, project_id: str) -> int:
        """Algorithm 2: Content Matching using keywords"""
        count = 0
        
        pages = await self.db.pages.find({"project_id": project_id}).to_list(length=1000)
        
        for source_page in pages:
            source_page_id = str(source_page["_id"])
            
            # Get keywords for source page
            source_keywords = await self.db.page_keywords.find({
                "page_id": source_page_id
            }).to_list(length=20)
            
            if not source_keywords:
                continue
            
            keyword_list = [kw["keyword"] for kw in source_keywords]
            
            # Find pages with matching keywords
            matching_pages = await self.db.page_keywords.find({
                "project_id": project_id,
                "keyword": {"$in": keyword_list},
                "page_id": {"$ne": source_page_id}
            }).to_list(length=100)
            
            # Group by page_id and count matches
            page_matches = {}
            for kw in matching_pages:
                page_id = kw["page_id"]
                if page_id not in page_matches:
                    page_matches[page_id] = {"count": 0, "keywords": []}
                page_matches[page_id]["count"] += 1
                page_matches[page_id]["keywords"].append(kw["keyword"])
            
            # Filter pages with 2+ matches
            for target_page_id, match_data in page_matches.items():
                if match_data["count"] < 2:
                    continue
                
                # Check if already exists
                existing = await self.db.link_opportunities.find_one({
                    "project_id": project_id,
                    "source_page_id": source_page_id,
                    "target_page_id": target_page_id
                })
                if existing:
                    continue
                
                target_page = await self.db.pages.find_one({"_id": ObjectId(target_page_id)})
                if not target_page:
                    continue
                
                gsc_data = await self._get_mock_gsc_data(source_page_id, target_page_id)
                
                # Use first matching keyword as anchor
                anchor_text = match_data["keywords"][0]
                confidence = min(match_data["count"] / len(keyword_list), 1.0) * 0.8
                
                opportunity = LinkOpportunity(
                    project_id=project_id,
                    source_page_id=source_page_id,
                    source_page_url=source_page["url"],
                    source_page_title=source_page.get("title", ""),
                    target_page_id=target_page_id,
                    target_page_url=target_page["url"],
                    target_page_title=target_page.get("title", ""),
                    anchor_text=anchor_text,
                    algorithm_type="content_matching",
                    confidence_score=confidence,
                    source_click_depth=source_page.get("click_depth", 0),
                    target_click_depth=target_page.get("click_depth", 0),
                    source_word_count=source_page.get("word_count", 0),
                    target_word_count=target_page.get("word_count", 0),
                    **gsc_data
                )
                
                await self.db.link_opportunities.insert_one(opportunity.dict(by_alias=True, exclude={"id"}))
                count += 1
        
        return count
    
    async def gsc_terms_algorithm(self, project_id: str) -> int:
        """Algorithm 3: GSC Terms (using mock data)"""
        count = 0
        
        pages = await self.db.pages.find({"project_id": project_id}).to_list(length=1000)
        
        for source_page in pages:
            source_page_id = str(source_page["_id"])
            
            # Get mock GSC queries for source page
            gsc_queries = await self.db.gsc_queries.find({
                "page_id": source_page_id
            }).to_list(length=10)
            
            if not gsc_queries:
                continue
            
            for query_doc in gsc_queries:
                query = query_doc["query"]
                
                # Find pages mentioning this query
                target_pages = await self.db.page_content.find({
                    "project_id": project_id,
                    "cleaned_text": {"$regex": query, "$options": "i"},
                    "page_id": {"$ne": source_page_id}
                }).to_list(length=10)
                
                for target_content in target_pages:
                    target_page_id = target_content["page_id"]
                    
                    # Check if already exists
                    existing = await self.db.link_opportunities.find_one({
                        "project_id": project_id,
                        "source_page_id": source_page_id,
                        "target_page_id": target_page_id
                    })
                    if existing:
                        continue
                    
                    target_page = await self.db.pages.find_one({"_id": ObjectId(target_page_id)})
                    if not target_page:
                        continue
                    
                    gsc_data = await self._get_mock_gsc_data(source_page_id, target_page_id)
                    
                    # Confidence based on GSC clicks
                    confidence = min((query_doc["clicks"] / 100) * 0.8, 0.9)
                    
                    opportunity = LinkOpportunity(
                        project_id=project_id,
                        source_page_id=source_page_id,
                        source_page_url=source_page["url"],
                        source_page_title=source_page.get("title", ""),
                        target_page_id=target_page_id,
                        target_page_url=target_page["url"],
                        target_page_title=target_page.get("title", ""),
                        anchor_text=query,
                        algorithm_type="gsc_terms",
                        confidence_score=confidence,
                        source_click_depth=source_page.get("click_depth", 0),
                        target_click_depth=target_page.get("click_depth", 0),
                        source_word_count=source_page.get("word_count", 0),
                        target_word_count=target_page.get("word_count", 0),
                        **gsc_data
                    )
                    
                    await self.db.link_opportunities.insert_one(opportunity.dict(by_alias=True, exclude={"id"}))
                    count += 1
        
        return count
    
    async def _get_mock_gsc_data(self, source_page_id: str, target_page_id: str) -> Dict[str, Any]:
        """Get mock GSC data for pages"""
        # Generate realistic mock data
        source_clicks = random.randint(0, 500)
        source_impressions = source_clicks * random.randint(10, 50)
        source_position = random.uniform(1, 20)
        
        target_clicks = random.randint(0, 300)
        target_impressions = target_clicks * random.randint(10, 50)
        target_position = random.uniform(1, 20)
        
        return {
            "source_gsc_clicks": source_clicks,
            "source_gsc_impressions": source_impressions,
            "source_gsc_position": source_position,
            "target_gsc_clicks": target_clicks,
            "target_gsc_impressions": target_impressions,
            "target_gsc_position": target_position
        }

opportunity_service = OpportunityService()
