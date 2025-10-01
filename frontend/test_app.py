"""
Simple test script for the Streamlit frontend
"""

import requests
import json
import sys
import os

# Add the current directory to the path to import app modules
sys.path.append(os.path.dirname(__file__))

from app import APIClient

def test_api_client():
    """Test the API client functionality"""
    
    # Test with local backend (adjust URL as needed)
    client = APIClient("http://localhost:8000")
    
    print("Testing API Client...")
    print("=" * 50)
    
    # Test health check
    print("1. Testing health check...")
    health = client.health_check()
    print(f"Health status: {health}")
    print()
    
    # Test Wikipedia fetch (only if backend is healthy)
    if health.get("status") == "healthy":
        print("2. Testing Wikipedia fetch...")
        wiki_result = client.fetch_wikipedia("Python programming")
        if wiki_result:
            print(f"Wikipedia title: {wiki_result.get('title')}")
            print(f"Summary length: {len(wiki_result.get('summary', ''))}")
            print(f"URL: {wiki_result.get('url')}")
        else:
            print("Failed to fetch Wikipedia data")
        print()
        
        # Test paraphrasing (only if we have text)
        if wiki_result:
            print("3. Testing paraphrasing...")
            para_result = client.paraphrase_text(wiki_result['summary'][:200])  # First 200 chars
            if para_result:
                print(f"Original length: {len(para_result.get('original_text', ''))}")
                print(f"Paraphrased length: {len(para_result.get('paraphrased_text', ''))}")
            else:
                print("Failed to paraphrase text")
            print()
        
        # Test complete workflow
        print("4. Testing complete workflow...")
        complete_result = client.process_topic("Artificial Intelligence")
        if complete_result:
            print(f"Topic: {complete_result.get('topic')}")
            print(f"Wikipedia title: {complete_result.get('wikipedia', {}).get('title')}")
            print(f"Paraphrased summary length: {len(complete_result.get('paraphrased_summary', ''))}")
        else:
            print("Failed to process complete workflow")
    
    else:
        print("Backend is not healthy, skipping API tests")

def test_streamlit_imports():
    """Test that all required modules can be imported"""
    
    print("Testing Streamlit imports...")
    print("=" * 50)
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import Streamlit: {e}")
    
    try:
        import requests
        print("✅ Requests imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import requests: {e}")
    
    try:
        import json
        print("✅ JSON imported successfully")
    except ImportError as e:
        print(f"❌ Failed to import json: {e}")

if __name__ == "__main__":
    print("Frontend Test Suite")
    print("=" * 50)
    print()
    
    test_streamlit_imports()
    print()
    
    # Only test API if backend URL is provided
    if len(sys.argv) > 1:
        backend_url = sys.argv[1]
        client = APIClient(backend_url)
        test_api_client()
    else:
        print("To test API client, provide backend URL as argument:")
        print("python test_app.py http://localhost:8000")
