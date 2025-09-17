"""
YouTube Input Component
Handles YouTube URL input, validation, and processing initiation
"""

import streamlit as st
import queue
from .session_manager import set_processing, update_progress
from .workers import start_youtube_processing


def render_youtube_section():
    """Render the YouTube URL input section"""
    st.subheader("🔗 YouTube Video URL")
    
    # URL input
    video_url = st.text_input(
        "Enter YouTube URL:",
        placeholder="https://www.youtube.com/watch?v=...",
        help="Paste the full YouTube video URL here. Long videos are automatically processed in 5-minute chunks."
    )
    
    # Processing information
    _render_processing_info()
    
    # Translation settings
    include_translation = _render_translation_options()
    
    # Example URLs
    video_url = _render_example_urls(video_url)
    
    # Convert button
    convert_clicked = _render_convert_button(video_url)
    
    return video_url, include_translation, convert_clicked


def _render_processing_info():
    """Render processing method information"""
    st.info("""
    **🔄 Processing Method:**
    - Videos are automatically split into 5-minute (300s) chunks
    - Each chunk is processed separately for optimal accuracy
    - All transcriptions are combined into a single document
    - Text is enhanced with AI-powered punctuation restoration
    - Automatic translation to Traditional Chinese included
    - No duration limits - process videos of any length!
    """)


def _render_translation_options():
    """Render translation options"""
    st.subheader("🌐 Translation Options")
    include_translation = st.checkbox(
        "Include Traditional Chinese translation", 
        value=True,
        help="Automatically translate the English transcription to Traditional Chinese"
    )
    return include_translation


def _render_example_urls(current_url):
    """Render example URLs section"""
    st.markdown("**💡 Try these example URLs for testing:**")
    col_ex1, col_ex2 = st.columns(2)
    
    with col_ex1:
        if st.button("📺 TED Talk Example", use_container_width=True):
            st.session_state.example_url = "https://www.youtube.com/watch?v=8S0FDjFBj8o"
            
    with col_ex2:
        if st.button("🎓 Tutorial Example", use_container_width=True):
            st.session_state.example_url = "https://www.youtube.com/watch?v=kqtD5dpn9C8"
    
    # Use example URL if clicked
    if hasattr(st.session_state, 'example_url'):
        current_url = st.session_state.example_url
        delattr(st.session_state, 'example_url')
    
    return current_url


def _render_convert_button(video_url):
    """Render the convert button"""
    col_btn1, col_btn2 = st.columns([1, 3])
    
    with col_btn1:
        convert_clicked = st.button(
            "🎬 Convert",
            type="primary",
            disabled=st.session_state.processing or not video_url,
            use_container_width=True
        )
    
    return convert_clicked


def handle_youtube_processing(video_url, include_translation):
    """Handle YouTube video processing initiation"""
    if _validate_youtube_url(video_url):
        # Set processing state
        set_processing(True)
        update_progress(0, "Initializing...")
        st.session_state.current_source = 'youtube'  # Track source type
        
        # Create result queue for thread communication
        st.session_state.result_queue = queue.Queue()
        
        # Start processing in background thread
        start_youtube_processing(
            video_url, 
            st.session_state.result_queue, 
            include_translation
        )
        
        return True
    else:
        st.error("❌ Invalid YouTube URL. Please enter a valid YouTube video URL.")
        return False


def _validate_youtube_url(video_url):
    """Validate YouTube URL format"""
    if not video_url:
        return False
    
    valid_prefixes = [
        'https://www.youtube.com/',
        'https://youtu.be/',
        'http://www.youtube.com/',
        'http://youtu.be/'
    ]
    
    return any(video_url.startswith(prefix) for prefix in valid_prefixes)
