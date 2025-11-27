from config.database import get_database
from datetime import datetime, date, timedelta
from bson import ObjectId
import random

class GSCMockService:
    @property
    def db(self):
        return get_database()
    
    async def generate_mock_data(self, project_id: str) -> int:
        """Generate mock GSC data for all pages"""
        pages = await self.db.pages.find({"project_id": project_id}).to_list(length=1000)
        count = 0
        
        today = date.today()
        
        for page in pages:
            page_id = str(page["_id"])
            click_depth = page.get("click_depth", 0)
            
            # Generate realistic metrics based on click depth
            click_depth_multiplier = {
                0: 1.0,   # Homepage
                1: 0.7,   # Top-level
                2: 0.4,   # Blog posts
                3: 0.2,   # Deep pages
                4: 0.1    # Very deep
            }.get(click_depth, 0.05)
            
            base_clicks = random.randint(0, 500)
            clicks = int(base_clicks * click_depth_multiplier)
            impressions = clicks * random.randint(10, 50)
            position = 1 + random.random() * 19
            ctr = clicks / impressions if impressions > 0 else 0.0
            
            # Store daily metrics (last 28 days)
            for i in range(28):
                metric_date = today - timedelta(days=i)
                
                # Add some variation per day
                daily_clicks = int(clicks * (0.7 + random.random() * 0.6))
                daily_impressions = int(impressions * (0.7 + random.random() * 0.6))
                daily_ctr = daily_clicks / daily_impressions if daily_impressions > 0 else 0.0
                
                await self.db.gsc_metrics.update_one(
                    {"page_id": page_id, "date": metric_date},
                    {"$set": {
                        "page_id": page_id,
                        "project_id": project_id,
                        "date": metric_date,
                        "clicks": daily_clicks,
                        "impressions": daily_impressions,
                        "ctr": daily_ctr,
                        "avg_position": position + random.uniform(-2, 2),
                        "created_at": datetime.utcnow()
                    }},
                    upsert=True
                )
            
            # Generate mock queries
            keywords = await self.db.page_keywords.find({"page_id": page_id}).limit(10).to_list(length=10)
            
            for kw in keywords:
                query = kw["keyword"]
                query_clicks = int(clicks * random.random() * 0.5)
                query_impressions = query_clicks * random.randint(10, 30)
                
                await self.db.gsc_queries.update_one(
                    {"page_id": page_id, "date": today, "query": query},
                    {"$set": {
                        "page_id": page_id,
                        "project_id": project_id,
                        "date": today,
                        "query": query,
                        "clicks": query_clicks,
                        "impressions": query_impressions,
                        "ctr": query_clicks / query_impressions if query_impressions > 0 else 0.0,
                        "avg_position": position + random.uniform(-3, 3),
                        "created_at": datetime.utcnow()
                    }},
                    upsert=True
                )
            
            count += 1
        
        # Update GSC integration status
        await self.db.gsc_integration.update_one(
            {"project_id": project_id},
            {"$set": {
                "project_id": project_id,
                "access_token": "mock_token",
                "refresh_token": "mock_refresh",
                "token_expires_at": datetime.utcnow() + timedelta(days=365),
                "site_url": "",
                "last_sync_at": datetime.utcnow(),
                "sync_status": "success",
                "sync_enabled": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }},
            upsert=True
        )
        
        return count

gsc_mock_service = GSCMockService()
