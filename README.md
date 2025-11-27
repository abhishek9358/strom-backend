# LinkStorm Backend

Complete backend implementation for LinkStorm - AI-powered internal linking system.

## Architecture

- **Framework**: FastAPI (Python)
- **Database**: MongoDB (21 collections)
- **Vector Store**: Pinecone (1536-dim embeddings)
- **Cache/Queue**: Redis
- **AI/ML**: Emergent LLM (OpenAI embeddings + Gemini NLP)

## Features

### Core Features
1. **Web Crawling** - Discover and crawl website pages
2. **Content Processing** - Extract keywords, generate embeddings
3. **AI Algorithms** - 3 algorithms for link opportunities:
   - Semantic Similarity (Pinecone)
   - Content Matching (Keywords)
   - GSC Terms (Mock data)
4. **Link Injection** - JavaScript snippet API for dynamic links
5. **Issue Detection** - Broken links, orphans, deep pages
6. **Mock GSC Data** - Realistic mock Google Search Console data

### API Endpoints (100+)

#### Authentication
- `POST /api/auth/register` - Register user
- `POST /api/auth/login` - Login
- `GET /api/auth/me` - Get current user
- `POST /api/auth/refresh` - Refresh token

#### Projects
- `GET /api/projects` - List projects
- `POST /api/projects` - Create project
- `GET /api/projects/{id}` - Get project
- `PATCH /api/projects/{id}` - Update project
- `DELETE /api/projects/{id}` - Delete project
- `GET /api/projects/{id}/stats` - Project stats

#### Crawling
- `POST /api/projects/{id}/crawl/start` - Start crawl
- `GET /api/projects/{id}/crawl/status` - Crawl status
- `GET /api/projects/{id}/crawl/history` - Crawl history

#### Pages
- `GET /api/projects/{id}/pages` - List pages
- `GET /api/projects/{id}/pages/{pageId}` - Get page

#### Opportunities
- `GET /api/projects/{id}/opportunities` - List opportunities
- `POST /api/projects/{id}/opportunities/generate` - Generate opportunities
- `GET /api/projects/{id}/opportunities/{oppId}` - Get opportunity
- `POST /api/projects/{id}/opportunities/{oppId}/accept` - Accept
- `POST /api/projects/{id}/opportunities/{oppId}/reject` - Reject
- `POST /api/projects/{id}/opportunities/bulk-accept` - Bulk accept

#### Injection (Public)
- `GET /api/inject/links/{projectId}?page={url}` - Get links for snippet
- `POST /api/inject/track` - Track injection

#### Issues
- `GET /api/projects/{id}/issues` - List issues
- `POST /api/projects/{id}/issues/scan` - Scan for issues
- `PATCH /api/projects/{id}/issues/{issueId}` - Resolve issue

## Installation

```bash
# Install dependencies
cd /app/backend
pip install -r requirements.txt

# Install Playwright browsers (for JavaScript rendering)
playwright install
```

## Environment Variables

All configured in `.env`:

```bash
# MongoDB
MONGO_URL="mongodb://localhost:27017"
DB_NAME="linkstorm"

# LLM
EMERGENT_LLM_KEY=sk-emergent-...

# Pinecone
PINECONE_API_KEY=pcsk_...
PINECONE_INDEX_NAME=linkstorm-embeddings

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET_KEY=your-secret-key
```

## Running

### 1. Start API Server

```bash
cd /app/backend
python server.py

# Or with uvicorn
uvicorn server:app --host 0.0.0.0 --port 8001 --reload
```

### 2. Start Background Workers

```bash
cd /app/backend
python start_workers.py
```

This starts:
- **Crawl Worker** - Processes crawl jobs
- **Process Worker** - Extracts keywords, generates embeddings
- **Opportunity Worker** - Generates link opportunities

## Workflow

1. **User creates project** → Triggers crawl job
2. **Crawl Worker** picks up job:
   - Discovers URLs from sitemap
   - Crawls pages (HTML fetching)
   - Extracts content, links
   - Adds pages to MongoDB
   - Queues content processing
3. **Process Worker** processes each page:
   - Extracts keywords (Gemini)
   - Generates embedding (OpenAI)
   - Stores in Pinecone
4. **Opportunity Worker** (after crawl completes):
   - Generates mock GSC data
   - Runs 3 AI algorithms
   - Creates opportunities
   - Scans for issues
5. **User reviews opportunities** via API
6. **User accepts opportunities**
7. **Links injected** via JS snippet on user's website

## Database Collections (21)

1. users
2. sessions
3. projects
4. pages
5. page_content
6. page_keywords
7. link_opportunities
8. implemented_links
9. internal_links
10. external_links
11. anchor_texts
12. issues
13. issue_details
14. crawl_history
15. crawl_queue
16. gsc_integration
17. gsc_metrics
18. gsc_queries
19. subscriptions
20. usage_tracking
21. notifications

## Testing

### Test Authentication

```bash
# Register
curl -X POST http://localhost:8001/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123","name":"Test User"}'

# Login
curl -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password123"}'
```

### Test Project Creation

```bash
# Create project (use token from login)
curl -X POST http://localhost:8001/api/projects \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"My Website","domain":"example.com","platform":"wordpress"}'
```

## Production Deployment

1. **Set secure JWT_SECRET_KEY** in production
2. **Use managed MongoDB** (Atlas)
3. **Use managed Redis** (AWS ElastiCache, Redis Cloud)
4. **Scale workers** - Run multiple instances
5. **Add monitoring** (Sentry, DataDog)
6. **Add rate limiting**
7. **Enable HTTPS**

## Troubleshooting

### Redis Connection Failed
- Install Redis: `sudo apt install redis-server`
- Start Redis: `sudo systemctl start redis`

### Pinecone Errors
- Verify API key in `.env`
- Check Pinecone dashboard for index status

### Worker Not Processing Jobs
- Check Redis connection
- Verify workers are running: `ps aux | grep python`
- Check worker logs

## License

MIT
