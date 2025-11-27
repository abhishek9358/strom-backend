import asyncio
import json
from config.database import connect_to_mongo, get_database
from config.redis import connect_to_redis, get_redis
from config.pinecone import init_pinecone
from services.opportunity_service import opportunity_service
from services.gsc_mock_service import gsc_mock_service
from services.issue_detector_service import issue_detector_service
from bson import ObjectId

class OpportunityWorker:
    def __init__(self):
        self.db = None
        self.redis = None
    
    async def start(self):
        """Start opportunity generation worker"""
        print("Starting Opportunity Worker...")
        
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
                job_data = await self.redis.brpop("opportunity:queue", timeout=5)
                
                if job_data:
                    queue_name, job_json = job_data
                    job = json.loads(job_json)
                    
                    project_id = job["project_id"]
                    
                    print(f"Generating opportunities for project {project_id}")
                    
                    # Process opportunities
                    await self.process_opportunities(project_id)
                
                await asyncio.sleep(1)
            
            except Exception as e:
                print(f"Error in opportunity worker: {e}")
                await asyncio.sleep(5)
    
    async def process_opportunities(self, project_id: str):
        """Generate opportunities and mock data"""
        try:
            # Step 1: Generate mock GSC data
            print(f"Generating mock GSC data for project {project_id}")
            gsc_count = await gsc_mock_service.generate_mock_data(project_id)
            print(f"Generated mock GSC data for {gsc_count} pages")
            
            # Step 2: Generate opportunities
            print(f"Generating opportunities for project {project_id}")
            opp_count = await opportunity_service.generate_opportunities(project_id)
            print(f"Generated {opp_count} opportunities")
            
            # Step 3: Scan for issues
            print(f"Scanning for issues in project {project_id}")
            issue_count = await issue_detector_service.scan_for_issues(project_id)
            print(f"Found {issue_count} issue types")
            
            print(f"Completed opportunity generation for project {project_id}")
            
        except Exception as e:
            print(f"Error processing opportunities: {e}")

if __name__ == "__main__":
    worker = OpportunityWorker()
    asyncio.run(worker.start())
