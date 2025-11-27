import asyncio
import json
from config.database import connect_to_mongo, close_mongo_connection, get_database
from config.redis import connect_to_redis, close_redis_connection, get_redis
from config.pinecone import init_pinecone
from services.crawler_service import crawler_service
from services.ai_service import ai_service
from services.gsc_mock_service import gsc_mock_service
from services.opportunity_service import opportunity_service
from services.issue_detector_service import issue_detector_service
from datetime import datetime
from bson import ObjectId

class CrawlWorker:
    def __init__(self):
        self.db = None
        self.redis = None
    
    async def start(self):
        """Start crawl worker"""
        print("Starting Crawl Worker...")
        
        # Connect to databases
        await connect_to_mongo()
        await connect_to_redis()
        init_pinecone()
        
        self.db = get_database()
        self.redis = get_redis()
        
        # Start processing jobs
        while True:
            try:
                # Get job from Redis queue
                job_data = await self.redis.brpop("crawl:queue", timeout=5)
                
                if job_data:
                    queue_name, job_json = job_data
                    job = json.loads(job_json)
                    
                    project_id = job["project_id"]
                    crawl_id = job["crawl_id"]
                    
                    print(f"Processing crawl job for project {project_id}")
                    
                    # Process crawl
                    await self.process_crawl(project_id, crawl_id)
                
                await asyncio.sleep(1)
            
            except Exception as e:
                print(f"Error in crawl worker: {e}")
                await asyncio.sleep(5)
    
    async def process_crawl(self, project_id: str, crawl_id: str):
        """Process complete crawl workflow"""
        try:
            # Update crawl history to running
            await self.db.crawl_history.update_one(
                {"_id": ObjectId(crawl_id)},
                {"$set": {"status": "running", "started_at": datetime.utcnow()}}
            )
            
            start_time = datetime.utcnow()
            
            # Step 1: Discover URLs
            print(f"Step 1: Discovering URLs for project {project_id}")
            urls = await crawler_service.discover_urls(project_id, crawl_id)
            print(f"Discovered {len(urls)} URLs")
            
            await self.db.crawl_history.update_one(
                {"_id": ObjectId(crawl_id)},
                {"$set": {"pages_discovered": len(urls)}}
            )
            
            # Step 2: Crawl pages
            print(f"Step 2: Crawling pages")
            pages_crawled = 0
            
            for url in urls:
                page_id = await crawler_service.crawl_page(project_id, url)
                if page_id:
                    pages_crawled += 1
                    
                    # Add to content processing queue
                    await self.redis.lpush(
                        "process:queue",
                        json.dumps({"project_id": project_id, "page_id": page_id})
                    )
                
                # Limit for demo - remove in production
                if pages_crawled >= 50:
                    break
            
            print(f"Crawled {pages_crawled} pages")
            
            # Update crawl history
            end_time = datetime.utcnow()
            duration = (end_time - start_time).total_seconds()
            
            await self.db.crawl_history.update_one(
                {"_id": ObjectId(crawl_id)},
                {"$set": {
                    "status": "completed",
                    "pages_crawled": pages_crawled,
                    "completed_at": end_time,
                    "duration_seconds": int(duration),
                    "pages_per_second": pages_crawled / duration if duration > 0 else 0
                }}
            )
            
            print(f"Crawl completed for project {project_id}")
            
        except Exception as e:
            print(f"Error processing crawl: {e}")
            await self.db.crawl_history.update_one(
                {"_id": ObjectId(crawl_id)},
                {"$set": {"status": "failed", "error_log": [str(e)]}}
            )

if __name__ == "__main__":
    worker = CrawlWorker()
    asyncio.run(worker.start())
