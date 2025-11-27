from emergentintegrations.llm.chat import LlmChat, UserMessage
from config.settings import settings
from config.database import get_database
from config.pinecone import get_pinecone_index
from models.page_keyword import PageKeyword
import json
import asyncio
from typing import List, Dict, Any
from bson import ObjectId

class AIService:
    @property
    def db(self):
        return get_database()
        self.llm_key = settings.EMERGENT_LLM_KEY
    
    async def extract_keywords(self, page_id: str, text: str) -> List[Dict[str, Any]]:
        """Extract keywords using Gemini"""
        # Use Gemini for keyword extraction
        chat = LlmChat(
            api_key=self.llm_key,
            session_id=f"keyword_extraction_{page_id}",
            system_message="You are an SEO keyword extraction expert. Extract relevant keywords, topics, and named entities from text."
        ).with_model("gemini", "gemini-2.5-flash")
        
        prompt = f"""Extract key topics, keywords, and named entities from the following text.
Return ONLY valid JSON with this exact structure:
{{
  "keywords": ["keyword1", "keyword2", ...],
  "entities": [{{"text": "Entity Name", "type": "BRAND"}}],
  "topics": ["topic1", "topic2"]
}}

Text: {text[:4000]}

JSON:"""
        
        try:
            message = UserMessage(text=prompt)
            response = await chat.send_message(message)
            
            # Parse JSON response
            try:
                # Extract JSON from response
                response_text = response.strip()
                if "```json" in response_text:
                    response_text = response_text.split("```json")[1].split("```")[0].strip()
                elif "```" in response_text:
                    response_text = response_text.split("```")[1].split("```")[0].strip()
                
                data = json.loads(response_text)
                keywords = data.get("keywords", [])
                entities = data.get("entities", [])
                topics = data.get("topics", [])
                
                # Combine all into keywords list
                all_keywords = []
                for kw in keywords[:10]:  # Limit to 10
                    all_keywords.append({
                        "keyword": kw.lower(),
                        "type": "noun_phrase",
                        "relevance": 0.8
                    })
                
                for entity in entities[:5]:
                    all_keywords.append({
                        "keyword": entity.get("text", "").lower(),
                        "type": "named_entity",
                        "relevance": 0.9
                    })
                
                for topic in topics[:5]:
                    all_keywords.append({
                        "keyword": topic.lower(),
                        "type": "topic",
                        "relevance": 0.7
                    })
                
                return all_keywords
            
            except json.JSONDecodeError:
                print(f"Failed to parse JSON from Gemini response: {response}")
                return []
        
        except Exception as e:
            print(f"Error extracting keywords: {e}")
            return []
    
    async def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding using OpenAI text-embedding-3-small"""
        # Truncate text to 8000 characters
        text = text[:8000]
        
        # Use OpenAI embeddings via Emergent LLM
        chat = LlmChat(
            api_key=self.llm_key,
            session_id="embedding_generation",
            system_message="Generate embeddings."
        ).with_model("openai", "text-embedding-3-small")
        
        try:
            # OpenAI embeddings work differently - we need to use the API directly
            import httpx
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.emergentagi.com/v1/embeddings",
                    headers={
                        "Authorization": f"Bearer {self.llm_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "text-embedding-3-small",
                        "input": text
                    },
                    timeout=30.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    embedding = data["data"][0]["embedding"]
                    return embedding
                else:
                    print(f"Embedding API error: {response.status_code} - {response.text}")
                    return []
        
        except Exception as e:
            print(f"Error generating embedding: {e}")
            return []
    
    async def store_embedding(self, page_id: str, project_id: str, embedding: List[float], metadata: Dict[str, Any]):
        """Store embedding in Pinecone"""
        index = get_pinecone_index()
        if not index:
            print("Pinecone index not available")
            return
        
        try:
            index.upsert(
                vectors=[{
                    "id": f"page_{page_id}",
                    "values": embedding,
                    "metadata": {
                        "pageId": page_id,
                        "projectId": project_id,
                        **metadata
                    }
                }]
            )
            print(f"Stored embedding for page {page_id}")
        except Exception as e:
            print(f"Error storing embedding in Pinecone: {e}")
    
    async def find_similar_pages(self, page_id: str, project_id: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Find similar pages using Pinecone"""
        index = get_pinecone_index()
        if not index:
            return []
        
        try:
            # Get embedding for source page
            result = index.fetch(ids=[f"page_{page_id}"])
            if not result or not result.vectors:
                return []
            
            vector = result.vectors[f"page_{page_id}"].values
            
            # Query for similar pages
            query_result = index.query(
                vector=vector,
                top_k=top_k + 1,  # +1 to exclude self
                include_metadata=True,
                filter={"projectId": project_id}
            )
            
            # Filter out self and return matches
            matches = []
            for match in query_result.matches:
                if match.metadata.get("pageId") != page_id:
                    matches.append({
                        "page_id": match.metadata.get("pageId"),
                        "score": match.score,
                        "url": match.metadata.get("url"),
                        "title": match.metadata.get("title")
                    })
            
            return matches[:top_k]
        
        except Exception as e:
            print(f"Error finding similar pages: {e}")
            return []

ai_service = AIService()
