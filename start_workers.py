#!/usr/bin/env python3
"""
Start all background workers

Usage:
    python start_workers.py

This will start:
- Crawl Worker (processes crawl jobs)
- Process Worker (extracts keywords and generates embeddings)
- Opportunity Worker (generates link opportunities)
"""

import asyncio
import sys
from workers.crawl_worker import CrawlWorker
from workers.process_worker import ProcessWorker
from workers.opportunity_worker import OpportunityWorker

async def start_all_workers():
    """Start all workers concurrently"""
    print("="*60)
    print("Starting LinkStorm Background Workers")
    print("="*60)
    
    # Create worker instances
    crawl_worker = CrawlWorker()
    process_worker = ProcessWorker()
    opportunity_worker = OpportunityWorker()
    
    # Start all workers concurrently
    await asyncio.gather(
        crawl_worker.start(),
        process_worker.start(),
        opportunity_worker.start(),
        return_exceptions=True
    )

if __name__ == "__main__":
    try:
        asyncio.run(start_all_workers())
    except KeyboardInterrupt:
        print("\n\nStopping workers...")
        sys.exit(0)
