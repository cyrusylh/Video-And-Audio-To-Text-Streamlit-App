import streamlit as st
import os
from datetime import datetime

# Import component modules
from components import (
    initialize_session_state,
    render_sidebar,
    render_youtube_section,
    handle_youtube_processing,
    render_audio_upload_section,
    render_audio_file_info,
    handle_audio_processing,
    render_video_upload_section,
    render_video_file_info,
    handle_video_processing,
    render_progress_section,
    render_results_section,
    render_error_section,
    render_cache_section
)

# Configure Streamlit page
st.set_page_config(
    page_title="YouTube & Audio to Text Converter",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
initialize_session_state()

def main():
    """Main application function"""
    # Page header
    st.title("🎬 YouTube & Audio/Video to Text Converter")
    st.markdown("""
    Convert YouTube videos, upload audio files, or upload video files to get accurate transcriptions with automatic translation to Traditional Chinese.
    Built with chunked processing for videos and audio files of any length!
    """)
    
    # Sidebar
    render_sidebar()
    
    # Main content area
    col1, col2, col3 = st.columns([1, 1, 1])
    
    # YouTube Section
    with col1:
        video_url, include_youtube_translation, youtube_convert_clicked = render_youtube_section()
        
        # Handle YouTube processing
        if youtube_convert_clicked:
            if handle_youtube_processing(video_url, include_youtube_translation):
                st.rerun()
    
    # Audio Upload Section  
    with col2:
        uploaded_audio_file, include_audio_translation, audio_process_clicked = render_audio_upload_section()
        
        # Show file info if file is uploaded
        if uploaded_audio_file:
            render_audio_file_info(uploaded_audio_file)
        
        # Handle audio processing
        if audio_process_clicked:
            if handle_audio_processing(uploaded_audio_file, include_audio_translation):
                st.rerun()
    
    # Video Upload Section
    with col3:
        uploaded_video_file, include_video_translation, video_process_clicked = render_video_upload_section()
        
        # Show file info if file is uploaded
        if uploaded_video_file:
            render_video_file_info(uploaded_video_file)
        
        # Handle video processing
        if video_process_clicked:
            if handle_video_processing(uploaded_video_file, include_video_translation):
                st.rerun()
    
    # Progress Section (shown during processing)
    if getattr(st.session_state, 'processing', False):
        st.markdown("---")
        render_progress_section()
        
        # Auto-refresh while processing to ensure UI updates
        import time
        time.sleep(0.5)  # Small delay
        st.rerun()
    
    # Results Section (shown after processing)
    render_results_section()
    
    # Error Section (shown if processing failed)
    render_error_section()
    
    # Cache Section (shown at the bottom)
    render_cache_section()
    
    # Footer
    _render_footer()


def _render_footer():
    """Render application footer"""
    st.markdown("---")
    
    # Statistics
    col_foot1, col_foot2, col_foot3 = st.columns(3)
    
    with col_foot1:
        processed_count = len(st.session_state.get('processed_files', []))
        st.metric("📊 Total Processed", processed_count)
    
    with col_foot2:
        cache_info = st.session_state.get('cache_info', {})
        cache_size = cache_info.get('total_size_mb', 0)
        st.metric("💾 Cache Size", f"{cache_size:.1f} MB")
    
    with col_foot3:
        current_time = datetime.now().strftime("%H:%M")
        st.metric("🕒 Current Time", current_time)
    
    # Footer text
    st.markdown(
        "<div style='text-align: center; color: #666; margin-top: 20px;'>"
        "🎥 YouTube & Audio/Video to Text Converter | Built with Streamlit<br>"
        "<small>Supports chunked processing for unlimited file sizes • YouTube URLs • Audio Files • Video Files</small>"
        "</div>",
        unsafe_allow_html=True
    )


if __name__ == "__main__":
    main()
