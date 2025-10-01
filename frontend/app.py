"""
Streamlit Frontend for Paraphrasing App
Provides user interface for topic input and displays results
"""

import streamlit as st
import requests
import json
from typing import Optional, Dict, Any
import time

# Page configuration
st.set_page_config(
    page_title="AI Paraphrasing Tool",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .subtitle {
        text-align: center;
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 3rem;
    }
    
    .result-container {
        background-color: #f8f9fa;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    
    .original-text {
        background-color: #e3f2fd;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #2196f3;
    }
    
    .paraphrased-text {
        background-color: #f3e5f5;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        border-left: 4px solid #9c27b0;
    }
    
    .error-message {
        background-color: #ffebee;
        color: #c62828;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #f44336;
    }
    
    .success-message {
        background-color: #e8f5e8;
        color: #2e7d32;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #4caf50;
    }
</style>
""", unsafe_allow_html=True)

# Configuration
BACKEND_URL = st.secrets.get("backend_url", "http://localhost:8000")

class APIClient:
    """Client for communicating with the FastAPI backend"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
    
    def health_check(self) -> Dict[str, Any]:
        """Check if the backend is healthy"""
        try:
            response = requests.get(f"{self.base_url}/health", timeout=5)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}
    
    def fetch_wikipedia(self, topic: str) -> Optional[Dict[str, Any]]:
        """Fetch Wikipedia summary for a topic"""
        try:
            response = requests.post(
                f"{self.base_url}/wikipedia",
                json={"topic": topic},
                timeout=15
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error fetching Wikipedia data: {e}")
            return None
    
    def paraphrase_text(self, text: str) -> Optional[Dict[str, Any]]:
        """Paraphrase text using LLM"""
        try:
            response = requests.post(
                f"{self.base_url}/paraphrase",
                json={"text": text},
                timeout=45
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error paraphrasing text: {e}")
            return None
    
    def process_topic(self, topic: str) -> Optional[Dict[str, Any]]:
        """Complete workflow: fetch and paraphrase"""
        try:
            response = requests.post(
                f"{self.base_url}/process",
                json={"topic": topic},
                timeout=60
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"Error processing topic: {e}")
            return None

def main():
    """Main application function"""
    
    # Initialize API client
    api_client = APIClient(BACKEND_URL)
    
    # Header
    st.markdown('<h1 class="main-header">🤖 AI Paraphrasing Tool</h1>', unsafe_allow_html=True)
    st.markdown('<p class="subtitle">Enter a topic to get Wikipedia summary and AI-powered paraphrasing</p>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Backend status
        st.subheader("Backend Status")
        health_status = api_client.health_check()
        
        if health_status.get("status") == "healthy":
            st.markdown('<div class="success-message">✅ Backend is healthy</div>', unsafe_allow_html=True)
            st.json(health_status)
        else:
            st.markdown('<div class="error-message">❌ Backend is unhealthy</div>', unsafe_allow_html=True)
            st.error(health_status.get("error", "Unknown error"))
        
        st.divider()
        
        # Processing options
        st.subheader("Processing Options")
        workflow_mode = st.radio(
            "Choose workflow:",
            ["Complete Process", "Step by Step"],
            help="Complete Process: Fetch Wikipedia + Paraphrase in one step\nStep by Step: Manual control over each step"
        )
        
        st.divider()
        
        # About
        st.subheader("About")
        st.info("""
        This app demonstrates:
        - Wikipedia API integration
        - LLM-powered paraphrasing
        - FastAPI backend
        - Streamlit frontend
        - Containerized deployment
        """)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📝 Input")
        
        # Topic input
        topic = st.text_input(
            "Enter a topic:",
            placeholder="e.g., Artificial Intelligence, Python Programming, Climate Change",
            help="Enter any topic you'd like to learn about and paraphrase"
        )
        
        # Process button
        if workflow_mode == "Complete Process":
            if st.button("🚀 Process Topic", type="primary", use_container_width=True):
                if topic:
                    process_complete_workflow(api_client, topic)
                else:
                    st.warning("Please enter a topic first!")
        
        else:  # Step by Step
            col_wiki, col_para = st.columns(2)
            
            with col_wiki:
                if st.button("📚 Get Wikipedia", use_container_width=True):
                    if topic:
                        fetch_wikipedia_step(api_client, topic)
                    else:
                        st.warning("Please enter a topic first!")
            
            with col_para:
                if st.button("🔄 Paraphrase", use_container_width=True):
                    if 'wikipedia_data' in st.session_state:
                        paraphrase_step(api_client)
                    else:
                        st.warning("Please fetch Wikipedia data first!")
    
    with col2:
        st.header("📊 Results")
        display_results()

def process_complete_workflow(api_client: APIClient, topic: str):
    """Process the complete workflow"""
    with st.spinner(f"Processing '{topic}'..."):
        # Progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        status_text.text("Fetching Wikipedia summary...")
        progress_bar.progress(25)
        time.sleep(0.5)
        
        status_text.text("Paraphrasing with AI...")
        progress_bar.progress(75)
        
        # Make API call
        result = api_client.process_topic(topic)
        
        progress_bar.progress(100)
        status_text.text("Complete!")
        time.sleep(0.5)
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
        if result:
            st.session_state['complete_result'] = result
            st.success("✅ Processing completed successfully!")
        else:
            st.error("❌ Failed to process topic")

def fetch_wikipedia_step(api_client: APIClient, topic: str):
    """Fetch Wikipedia data step"""
    with st.spinner(f"Fetching Wikipedia data for '{topic}'..."):
        result = api_client.fetch_wikipedia(topic)
        if result:
            st.session_state['wikipedia_data'] = result
            st.success("✅ Wikipedia data fetched successfully!")
        else:
            st.error("❌ Failed to fetch Wikipedia data")

def paraphrase_step(api_client: APIClient):
    """Paraphrase text step"""
    wikipedia_data = st.session_state.get('wikipedia_data')
    if not wikipedia_data:
        st.error("No Wikipedia data available")
        return
    
    with st.spinner("Paraphrasing text with AI..."):
        result = api_client.paraphrase_text(wikipedia_data['summary'])
        if result:
            st.session_state['paraphrase_result'] = result
            st.success("✅ Text paraphrased successfully!")
        else:
            st.error("❌ Failed to paraphrase text")

def display_results():
    """Display the results"""
    
    # Complete workflow results
    if 'complete_result' in st.session_state:
        result = st.session_state['complete_result']
        
        st.subheader(f"📖 Topic: {result['topic']}")
        
        # Wikipedia section
        wiki_data = result['wikipedia']
        st.markdown("### 📚 Wikipedia Summary")
        st.markdown(f"**Title:** [{wiki_data['title']}]({wiki_data['url']})")
        
        with st.expander("Original Wikipedia Text", expanded=True):
            st.markdown(f'<div class="original-text">{wiki_data["summary"]}</div>', unsafe_allow_html=True)
        
        # Paraphrased section
        st.markdown("### 🤖 AI Paraphrased Version")
        with st.expander("Paraphrased Text", expanded=True):
            st.markdown(f'<div class="paraphrased-text">{result["paraphrased_summary"]}</div>', unsafe_allow_html=True)
        
        # Comparison metrics
        original_words = len(wiki_data['summary'].split())
        paraphrased_words = len(result['paraphrased_summary'].split())
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Original Words", original_words)
        with col2:
            st.metric("Paraphrased Words", paraphrased_words)
        with col3:
            change = paraphrased_words - original_words
            st.metric("Word Difference", paraphrased_words, delta=change)
    
    # Step-by-step results
    elif 'wikipedia_data' in st.session_state or 'paraphrase_result' in st.session_state:
        
        # Wikipedia results
        if 'wikipedia_data' in st.session_state:
            wiki_data = st.session_state['wikipedia_data']
            st.markdown("### 📚 Wikipedia Summary")
            st.markdown(f"**Title:** [{wiki_data['title']}]({wiki_data['url']})")
            
            with st.expander("Wikipedia Text", expanded=True):
                st.markdown(f'<div class="original-text">{wiki_data["summary"]}</div>', unsafe_allow_html=True)
        
        # Paraphrase results
        if 'paraphrase_result' in st.session_state:
            para_data = st.session_state['paraphrase_result']
            st.markdown("### 🤖 Paraphrased Version")
            
            with st.expander("Paraphrased Text", expanded=True):
                st.markdown(f'<div class="paraphrased-text">{para_data["paraphrased_text"]}</div>', unsafe_allow_html=True)
    
    else:
        st.info("👆 Enter a topic above to see results here")
    
    # Clear results button
    if st.session_state:
        if st.button("🗑️ Clear Results", use_container_width=True):
            # Clear all session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

if __name__ == "__main__":
    main()
