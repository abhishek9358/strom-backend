from config.database import get_database
from config.redis import get_redis
from models.crawl_history import CrawlHistory
from models.crawl_queue import CrawlQueue
from models.page import Page
from models.page_content import PageContent, Heading, Image
from utils.url_utils import normalize_url, get_domain, is_internal_link, make_absolute_url
from utils.security import hash_string
from utils.html_utils import (
    clean_html, extract_title, extract_meta_description, extract_canonical,
    extract_headings, extract_links, extract_images, check_noindex, check_nofollow
)
from utils.security import hash_content
import aiohttp
import asyncio
from bs4 import BeautifulSoup
from datetime import datetime
from bson import ObjectId
from typing import List, Dict, Optional
import json

class CrawlerService:
    @property
    def db(self):
        return get_database()
    
    async def start_crawl(self, project_id: str, crawl_type: str = "full") -> str:
        """Start crawl job for project"""
        # Create crawl history
        crawl_history = CrawlHistory(
            project_id=project_id,
            crawl_type=crawl_type,
            status="queued",
            started_at=datetime.utcnow()
        )
        
        result = await self.db.crawl_history.insert_one(crawl_history.dict(by_alias=True, exclude={"id"}))
        crawl_id = str(result.inserted_id)
        
        # Add to Redis queue
        redis_client = get_redis()
        if redis_client:
            try:
                await redis_client.lpush(
                    "crawl:queue",
                    json.dumps({"project_id": project_id, "crawl_id": crawl_id, "crawl_type": crawl_type})
                )
            except Exception as e:
                print(f"Redis not available, skipping queue: {e}")
        
        return crawl_id
    
    async def discover_urls(self, project_id: str, crawl_id: str) -> List[str]:
        """Discover URLs from sitemap and homepage"""
        project = await self.db.projects.find_one({"_id": ObjectId(project_id)})
        if not project:
            return []
        
        base_url = project["full_url"]
        urls = set()
        
        # Try sitemap.xml
        sitemap_urls = await self._fetch_sitemap(base_url)
        urls.update(sitemap_urls)
        
        # If no sitemap, start with homepage
        if not urls:
            urls.add(base_url)
        
        # Add to crawl queue
        for url in urls:
            url_hash = hash_string(url)
            queue_item = CrawlQueue(
                project_id=project_id,
                crawl_history_id=crawl_id,
                url=url,
                url_hash=url_hash,
                priority=10 if url == base_url else 5
            )
            await self.db.crawl_queue.insert_one(queue_item.dict(by_alias=True, exclude={"id"}))
        
        return list(urls)
    
    async def _fetch_sitemap(self, base_url: str) -> List[str]:
        """Fetch URLs from sitemap.xml"""
        sitemap_url = f"{base_url}/sitemap.xml"
        urls = []
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(sitemap_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        text = await response.text()
                        soup = BeautifulSoup(text, 'xml')
                        urls = [loc.text for loc in soup.find_all('loc')]
        except Exception as e:
            print(f"Error fetching sitemap: {e}")
        
        return urls
    
    async def crawl_page(self, project_id: str, url: str) -> Optional[str]:
        """Crawl single page"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    http_status = response.status
                    if http_status != 200:
                        return None
                    
                    html = await response.text()
                    
                    # Extract data
                    title = extract_title(html)
                    meta_desc = extract_meta_description(html)
                    canonical = extract_canonical(html)
                    cleaned_text = clean_html(html)
                    headings = extract_headings(html)
                    images = extract_images(html)
                    noindex = check_noindex(html)
                    nofollow = check_nofollow(html)
                    
                    # Calculate hashes
                    url_hash = hash_string(url)
                    content_hash = hash_content(cleaned_text)
                    word_count = len(cleaned_text.split())
                    
                    # Check if page exists
                    existing_page = await self.db.pages.find_one({
                        "project_id": project_id,
                        "url_hash": url_hash
                    })
                    
                    if existing_page:
                        # Update existing page
                        page_id = str(existing_page["_id"])
                        await self.db.pages.update_one(
                            {"_id": ObjectId(page_id)},
                            {"$set": {
                                "title": title,
                                "meta_description": meta_desc,
                                "canonical_url": canonical,
                                "content_hash": content_hash,
                                "word_count": word_count,
                                "http_status": http_status,
                                "noindex": noindex,
                                "nofollow": nofollow,
                                "last_crawled_at": datetime.utcnow(),
                                "updated_at": datetime.utcnow()
                            }}
                        )
                    else:
                        # Create new page
                        page = Page(
                            project_id=project_id,
                            url=url,
                            url_hash=url_hash,
                            title=title,
                            meta_description=meta_desc,
                            canonical_url=canonical,
                            content_hash=content_hash,
                            word_count=word_count,
                            http_status=http_status,
                            noindex=noindex,
                            nofollow=nofollow,
                            indexable=not noindex,
                            last_crawled_at=datetime.utcnow()
                        )
                        result = await self.db.pages.insert_one(page.dict(by_alias=True, exclude={"id"}))
                        page_id = str(result.inserted_id)
                    
                    # Store content
                    await self.db.page_content.update_one(
                        {"page_id": page_id},
                        {"$set": {
                            "page_id": page_id,
                            "project_id": project_id,
                            "cleaned_text": cleaned_text,
                            "raw_html": html[:50000],  # Truncate large HTML
                            "headings": headings,
                            "images": images,
                            "metadata": {
                                "og_title": title,
                                "og_description": meta_desc
                            },
                            "created_at": datetime.utcnow()
                        }},
                        upsert=True
                    )
                    
                    # Extract and store links
                    await self._extract_and_store_links(project_id, page_id, url, html)
                    
                    return page_id
        
        except Exception as e:
            print(f"Error crawling {url}: {e}")
            return None
    
    async def _extract_and_store_links(self, project_id: str, page_id: str, page_url: str, html: str):
        """Extract and store internal/external links"""
        project = await self.db.projects.find_one({"_id": ObjectId(project_id)})
        base_domain = project["domain"]
        
        links = extract_links(html, page_url)
        
        for link in links:
            href = link["href"]
            absolute_url = make_absolute_url(href, page_url)
            
            if is_internal_link(absolute_url, base_domain):
                # Internal link
                target_url_hash = hash_string(normalize_url(absolute_url))
                target_page = await self.db.pages.find_one({
                    "project_id": project_id,
                    "url_hash": target_url_hash
                })
                
                if target_page:
                    # Store internal link
                    await self.db.internal_links.update_one(
                        {
                            "project_id": project_id,
                            "source_page_id": page_id,
                            "target_page_id": str(target_page["_id"])
                        },
                        {"$set": {
                            "source_page_url": page_url,
                            "target_page_url": absolute_url,
                            "anchor_text": link["text"],
                            "last_seen_at": datetime.utcnow(),
                            "updated_at": datetime.utcnow()
                        }},
                        upsert=True
                    )
            else:
                # External link
                target_domain = get_domain(absolute_url)
                await self.db.external_links.update_one(
                    {
                        "project_id": project_id,
                        "source_page_id": page_id,
                        "target_url": absolute_url
                    },
                    {"$set": {
                        "target_domain": target_domain,
                        "anchor_text": link["text"],
                        "last_seen_at": datetime.utcnow()
                    }},
                    upsert=True
                )

crawler_service = CrawlerService()
