from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import ASCENDING, DESCENDING
import os
from dotenv import load_dotenv

load_dotenv()

MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'linkstorm')

class Database:
    client: AsyncIOMotorClient = None
    db = None

# Global database instance
db_instance = Database()

async def connect_to_mongo():
    """Connect to MongoDB"""
    db_instance.client = AsyncIOMotorClient(MONGO_URL)
    db_instance.db = db_instance.client[DB_NAME]
    print(f"Connected to MongoDB: {DB_NAME}")
    
    # Create indexes
    await create_indexes()

async def close_mongo_connection():
    """Close MongoDB connection"""
    if db_instance.client:
        db_instance.client.close()
        print("Closed MongoDB connection")

async def create_indexes():
    """Create database indexes for performance"""
    db = db_instance.db
    
    # Users
    await db.users.create_index([("email", ASCENDING)], unique=True)
    await db.users.create_index([("created_at", DESCENDING)])
    
    # Sessions
    await db.sessions.create_index([("token", ASCENDING)], unique=True)
    await db.sessions.create_index([("user_id", ASCENDING)])
    await db.sessions.create_index([("expires_at", ASCENDING)], expireAfterSeconds=0)  # TTL
    
    # Projects
    await db.projects.create_index([("user_id", ASCENDING)])
    await db.projects.create_index([("domain", ASCENDING), ("user_id", ASCENDING)], unique=True)
    await db.projects.create_index([("status", ASCENDING)])
    
    # Pages
    await db.pages.create_index([("project_id", ASCENDING), ("url_hash", ASCENDING)], unique=True)
    await db.pages.create_index([("project_id", ASCENDING), ("click_depth", ASCENDING)])
    await db.pages.create_index([("project_id", ASCENDING), ("indexable", ASCENDING)])
    await db.pages.create_index([("content_hash", ASCENDING)])
    await db.pages.create_index([("last_crawled_at", DESCENDING)])
    
    # Page Content
    await db.page_content.create_index([("page_id", ASCENDING)], unique=True)
    await db.page_content.create_index([("project_id", ASCENDING)])
    
    # Page Keywords
    await db.page_keywords.create_index([("page_id", ASCENDING), ("keyword", ASCENDING)], unique=True)
    await db.page_keywords.create_index([("project_id", ASCENDING), ("keyword", ASCENDING)])
    await db.page_keywords.create_index([("keyword_type", ASCENDING)])
    
    # Link Opportunities
    await db.link_opportunities.create_index([("project_id", ASCENDING), ("status", ASCENDING)])
    await db.link_opportunities.create_index([("source_page_id", ASCENDING)])
    await db.link_opportunities.create_index([("target_page_id", ASCENDING)])
    await db.link_opportunities.create_index([("confidence_score", DESCENDING)])
    await db.link_opportunities.create_index([("algorithm_type", ASCENDING)])
    await db.link_opportunities.create_index([("created_at", DESCENDING)])
    
    # Implemented Links
    await db.implemented_links.create_index([("opportunity_id", ASCENDING)], unique=True)
    await db.implemented_links.create_index([("project_id", ASCENDING), ("is_active", ASCENDING)])
    await db.implemented_links.create_index([("source_page_id", ASCENDING)])
    
    # Internal Links
    await db.internal_links.create_index([("project_id", ASCENDING), ("source_page_id", ASCENDING)])
    await db.internal_links.create_index([("project_id", ASCENDING), ("target_page_id", ASCENDING)])
    await db.internal_links.create_index([("is_broken", ASCENDING)])
    await db.internal_links.create_index([("is_linkstorm_added", ASCENDING)])
    
    # External Links
    await db.external_links.create_index([("project_id", ASCENDING), ("source_page_id", ASCENDING)])
    await db.external_links.create_index([("target_domain", ASCENDING)])
    
    # Anchor Texts
    await db.anchor_texts.create_index([("project_id", ASCENDING), ("anchor_text", ASCENDING)], unique=True)
    await db.anchor_texts.create_index([("total_count", DESCENDING)])
    
    # Issues
    await db.issues.create_index([("project_id", ASCENDING), ("status", ASCENDING)])
    await db.issues.create_index([("issue_type", ASCENDING)])
    await db.issues.create_index([("severity", ASCENDING)])
    await db.issues.create_index([("detected_at", DESCENDING)])
    
    # Issue Details
    await db.issue_details.create_index([("issue_id", ASCENDING)])
    await db.issue_details.create_index([("page_id", ASCENDING)])
    
    # Crawl History
    await db.crawl_history.create_index([("project_id", ASCENDING), ("started_at", DESCENDING)])
    await db.crawl_history.create_index([("status", ASCENDING)])
    
    # Crawl Queue
    await db.crawl_queue.create_index([("project_id", ASCENDING), ("status", ASCENDING), ("priority", DESCENDING)])
    await db.crawl_queue.create_index([("url_hash", ASCENDING)])
    
    # GSC Integration
    await db.gsc_integration.create_index([("project_id", ASCENDING)], unique=True)
    
    # GSC Metrics
    await db.gsc_metrics.create_index([("page_id", ASCENDING), ("date", ASCENDING)], unique=True)
    await db.gsc_metrics.create_index([("project_id", ASCENDING), ("date", ASCENDING)])
    await db.gsc_metrics.create_index([("date", ASCENDING)])
    
    # GSC Queries
    await db.gsc_queries.create_index([("page_id", ASCENDING), ("date", ASCENDING), ("query", ASCENDING)], unique=True)
    await db.gsc_queries.create_index([("project_id", ASCENDING), ("query", ASCENDING)])
    
    # Subscriptions
    await db.subscriptions.create_index([("user_id", ASCENDING)], unique=True)
    await db.subscriptions.create_index([("status", ASCENDING)])
    await db.subscriptions.create_index([("current_period_end", ASCENDING)])
    
    # Usage Tracking
    await db.usage_tracking.create_index([("project_id", ASCENDING), ("date", ASCENDING)], unique=True)
    await db.usage_tracking.create_index([("user_id", ASCENDING), ("date", ASCENDING)])
    
    # Notifications
    await db.notifications.create_index([("user_id", ASCENDING), ("read", ASCENDING)])
    await db.notifications.create_index([("created_at", DESCENDING)])
    
    print("Database indexes created successfully")

def get_database():
    """Get database instance"""
    return db_instance.db
