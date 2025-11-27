import asyncio
import json
from config.database import connect_to_mongo, get_database
from config.redis import connect_to_redis, get_redis
from config.pinecone import init_pinecone
from services.ai_service import ai_service
from bson import ObjectId

class ProcessWorker:
    def __init__(self):
        self.db = None
        self.redis = None
    
    async def start(self):
        """Start content processing worker"""
        print("Starting Process Worker...")
        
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
                job_data = await self.redis.brpop("process:queue", timeout=5)
                
                if job_data:
                    queue_name, job_json = job_data
                    job = json.loads(job_json)
                    
                    project_id = job["project_id"]
                    page_id = job["page_id"]
                    
                    print(f"Processing content for page {page_id}")
                    
                    # Process page
                    await self.process_page(project_id, page_id)
                
                await asyncio.sleep(1)
            
            except Exception as e:
                print(f"Error in process worker: {e}")
                await asyncio.sleep(5)
    
    async def process_page(self, project_id: str, page_id: str):
        """Process page content (keywords + embeddings)"""
        try:
            # Get page content
            page_content = await self.db.page_content.find_one({"page_id": page_id})
            if not page_content:
                print(f"No content found for page {page_id}")
                return
            
            cleaned_text = page_content["cleaned_text"]
            
            # Step 1: Extract keywords
            print(f"Extracting keywords for page {page_id}")
            keywords = await ai_service.extract_keywords(page_id, cleaned_text)
            
            # Store keywords
            for kw_data in keywords:
                await self.db.page_keywords.update_one(
                    {"page_id": page_id, "keyword": kw_data["keyword"]},
                    {"$set": {
                        "page_id": page_id,
                        "project_id": project_id,
                        "keyword": kw_data["keyword"],
                        "keyword_type": kw_data["type"],
                        "relevance_score": kw_data["relevance"],
                        "frequency": 1
                    }},
                    upsert=True
                )
            
            print(f"Extracted {len(keywords)} keywords for page {page_id}")
            
            # Step 2: Generate embedding
            print(f"Generating embedding for page {page_id}")
            embedding = await ai_service.generate_embedding(cleaned_text)
            
            if embedding:
                # Get page metadata
                page = await self.db.pages.find_one({"_id": ObjectId(page_id)})
                
                # Store in Pinecone
                await ai_service.store_embedding(
                    page_id,
                    project_id,
                    embedding,
                    {
                        "url": page["url"],
                        "title": page.get("title", ""),
                        "click_depth": page.get("click_depth", 0),
                        "word_count": page.get("word_count", 0)
                    }
                )
                print(f"Stored embedding for page {page_id}")
            
        except Exception as e:
            print(f"Error processing page {page_id}: {e}")

if __name__ == "__main__":
    worker = ProcessWorker()
    asyncio.run(worker.start())
