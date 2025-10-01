"""
FastAPI Backend for Paraphrasing App
Handles Wikipedia API integration and LLM paraphrasing requests
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
import logging
from typing import Optional
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Paraphrasing API",
    description="Backend service for fetching Wikipedia summaries and paraphrasing with LLM",
    version="1.0.0"
)

# CORS middleware for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class TopicRequest(BaseModel):
    topic: str

class WikipediaResponse(BaseModel):
    title: str
    summary: str
    url: str

class ParaphraseRequest(BaseModel):
    text: str

class ParaphraseResponse(BaseModel):
    original_text: str
    paraphrased_text: str

class CombinedResponse(BaseModel):
    topic: str
    wikipedia: WikipediaResponse
    paraphrased_summary: str

# Configuration
WIKIPEDIA_API_URL = "https://en.wikipedia.org/api/rest_v1/page/summary"
LLM_API_URL = os.getenv("LLM_API_URL", "http://localhost:8001")  # University LLM API
LLM_API_KEY = os.getenv("LLM_API_KEY", "")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Paraphrasing API is running", "status": "healthy"}

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "wikipedia_api": "available",
        "llm_api_configured": bool(LLM_API_URL),
        "version": "1.0.0"
    }

@app.post("/wikipedia", response_model=WikipediaResponse)
async def fetch_wikipedia_summary(request: TopicRequest):
    """
    Fetch Wikipedia summary for a given topic
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{WIKIPEDIA_API_URL}/{request.topic.replace(' ', '_')}",
                timeout=10.0
            )
            
            if response.status_code == 404:
                raise HTTPException(
                    status_code=404, 
                    detail=f"Wikipedia page not found for topic: {request.topic}"
                )
            
            response.raise_for_status()
            data = response.json()
            
            return WikipediaResponse(
                title=data.get("title", request.topic),
                summary=data.get("extract", "No summary available"),
                url=data.get("content_urls", {}).get("desktop", {}).get("page", "")
            )
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=408, detail="Wikipedia API request timed out")
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=e.response.status_code, detail=f"Wikipedia API error: {e}")
    except Exception as e:
        logger.error(f"Error fetching Wikipedia summary: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/paraphrase", response_model=ParaphraseResponse)
async def paraphrase_text(request: ParaphraseRequest):
    """
    Paraphrase text using the university's LLM API
    """
    try:
        # Prepare the prompt for the LLM
        prompt = f"""Please paraphrase the following text while maintaining its original meaning and key information. Make it clear, concise, and well-structured:

{request.text}

Paraphrased version:"""

        # Configure headers for LLM API
        headers = {"Content-Type": "application/json"}
        if LLM_API_KEY:
            headers["Authorization"] = f"Bearer {LLM_API_KEY}"

        # Prepare payload (adjust based on your university's LLM API format)
        payload = {
            "prompt": prompt,
            "max_tokens": 500,
            "temperature": 0.7,
            "stop": ["\n\n"]
        }

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{LLM_API_URL}/generate",  # Adjust endpoint as needed
                json=payload,
                headers=headers,
                timeout=30.0
            )
            
            response.raise_for_status()
            llm_data = response.json()
            
            # Extract paraphrased text (adjust based on API response format)
            paraphrased = llm_data.get("generated_text", "").strip()
            if not paraphrased:
                paraphrased = llm_data.get("choices", [{}])[0].get("text", "").strip()
            
            if not paraphrased:
                raise HTTPException(
                    status_code=500, 
                    detail="LLM API returned empty response"
                )
            
            return ParaphraseResponse(
                original_text=request.text,
                paraphrased_text=paraphrased
            )
            
    except httpx.TimeoutException:
        raise HTTPException(status_code=408, detail="LLM API request timed out")
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=e.response.status_code, 
            detail=f"LLM API error: {e}"
        )
    except Exception as e:
        logger.error(f"Error paraphrasing text: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@app.post("/process", response_model=CombinedResponse)
async def process_topic(request: TopicRequest):
    """
    Complete workflow: fetch Wikipedia summary and paraphrase it
    """
    try:
        # Step 1: Fetch Wikipedia summary
        wiki_response = await fetch_wikipedia_summary(request)
        
        # Step 2: Paraphrase the summary
        paraphrase_request = ParaphraseRequest(text=wiki_response.summary)
        paraphrase_response = await paraphrase_text(paraphrase_request)
        
        return CombinedResponse(
            topic=request.topic,
            wikipedia=wiki_response,
            paraphrased_summary=paraphrase_response.paraphrased_text
        )
        
    except Exception as e:
        logger.error(f"Error processing topic {request.topic}: {e}")
        raise

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
