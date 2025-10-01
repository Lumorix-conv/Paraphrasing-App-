"""
Test suite for the FastAPI backend
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock
import httpx

from main import app

client = TestClient(app)

def test_root_endpoint():
    """Test the root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["message"] == "Paraphrasing API is running"

def test_health_check():
    """Test the health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data

@patch("httpx.AsyncClient.get")
def test_wikipedia_endpoint_success(mock_get):
    """Test successful Wikipedia API call"""
    # Mock Wikipedia API response
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "title": "Python (programming language)",
        "extract": "Python is a high-level programming language.",
        "content_urls": {
            "desktop": {
                "page": "https://en.wikipedia.org/wiki/Python_(programming_language)"
            }
        }
    }
    mock_response.raise_for_status = AsyncMock()
    mock_get.return_value = mock_response
    
    response = client.post("/wikipedia", json={"topic": "Python"})
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Python (programming language)"
    assert "Python is a high-level programming language" in data["summary"]

@patch("httpx.AsyncClient.get")
def test_wikipedia_endpoint_not_found(mock_get):
    """Test Wikipedia API 404 response"""
    mock_response = AsyncMock()
    mock_response.status_code = 404
    mock_get.return_value = mock_response
    
    response = client.post("/wikipedia", json={"topic": "NonexistentTopic123"})
    assert response.status_code == 404

@patch("httpx.AsyncClient.post")
def test_paraphrase_endpoint_success(mock_post):
    """Test successful paraphrasing"""
    # Mock LLM API response
    mock_response = AsyncMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "generated_text": "This is a paraphrased version of the text."
    }
    mock_response.raise_for_status = AsyncMock()
    mock_post.return_value = mock_response
    
    response = client.post("/paraphrase", json={
        "text": "This is the original text to be paraphrased."
    })
    assert response.status_code == 200
    data = response.json()
    assert data["original_text"] == "This is the original text to be paraphrased."
    assert data["paraphrased_text"] == "This is a paraphrased version of the text."

def test_invalid_request():
    """Test invalid request format"""
    response = client.post("/wikipedia", json={})
    assert response.status_code == 422  # Validation error

if __name__ == "__main__":
    pytest.main([__file__])
