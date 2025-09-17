"""
Video Upload Component
Handles video file uploads, validation, and processing initiation
"""

import streamlit as st
import queue
import tempfile
import os
from .session_manager import set_processing, update_progress
from .workers import start_video_processing


def render_video_upload_section():
    """Render the video upload section"""
    st.subheader("🎬 Video File Upload")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Upload a video file:",
        type=['mp4', 'avi', 'mov', 'mkv', 'wmv', 'flv', 'webm', '3gp'],
        help="Supported formats: MP4, AVI, MOV, MKV, WMV, FLV, WebM, 3GP. Video will be converted to audio for processing."
    )
    
    # Processing information
    _render_video_processing_info()
    
    # Translation settings
    include_translation = _render_video_translation_options()
    
    # Process button
    process_clicked = _render_process_button(uploaded_file)
    
    return uploaded_file, include_translation, process_clicked


def _render_video_processing_info():
    """Render video processing information"""
    st.info("""
    **🔄 Video Processing Method:**
    - Video files are automatically converted to audio format
    - Audio is then split into 5-minute (300s) chunks for processing
    - Each chunk is transcribed separately for optimal accuracy
    - All transcriptions are combined into a single document
    - Text is enhanced with AI-powered punctuation restoration
    - Automatic translation to Traditional Chinese included
    - Process video files of any length!
    """)


def _render_video_translation_options():
    """Render translation options for video"""
    st.subheader("🌐 Translation Options")
    include_translation = st.checkbox(
        "Include Traditional Chinese translation",
        value=True,
        key="video_translation",
        help="Automatically translate the English transcription to Traditional Chinese"
    )
    return include_translation


def _render_process_button(uploaded_file):
    """Render the process button"""
    col_btn1, col_btn2 = st.columns([1, 3])
    
    with col_btn1:
        process_clicked = st.button(
            "🎬 Process",
            type="primary",
            disabled=st.session_state.processing or not uploaded_file,
            use_container_width=True,
            key="video_process_btn"
        )
    
    return process_clicked


def render_video_file_info(uploaded_file):
    """Render information about the uploaded video file"""
    if uploaded_file:
        st.markdown("**📁 File Information:**")
        
        # Basic file info
        file_size_mb = uploaded_file.size / (1024 * 1024)
        
        col_info1, col_info2, col_info3 = st.columns(3)
        
        with col_info1:
            st.metric("📝 File Name", uploaded_file.name)
        
        with col_info2:
            st.metric("📊 File Size", f"{file_size_mb:.2f} MB")
        
        with col_info3:
            st.metric("🎬 Format", uploaded_file.type.split('/')[-1].upper())
        
        # Processing estimate
        _render_processing_estimate(file_size_mb)


def _render_processing_estimate(file_size_mb):
    """Render processing time estimate"""
    # Rough estimate: 1MB ≈ 1 minute of video ≈ 1-2 minutes processing time
    estimated_video_minutes = file_size_mb
    estimated_processing_minutes = estimated_video_minutes * 1.5  # Conservative estimate
    
    if estimated_processing_minutes < 1:
        estimate_text = "< 1 minute"
    elif estimated_processing_minutes < 60:
        estimate_text = f"~{int(estimated_processing_minutes)} minutes"
    else:
        estimate_text = f"~{int(estimated_processing_minutes/60)} hours"
    
    st.info(f"⏱️ **Estimated processing time:** {estimate_text}")
    st.warning("📹 **Note:** Video will be converted to audio first, then processed like an audio file.")


def handle_video_processing(uploaded_file, include_translation):
    """Handle video file processing initiation"""
    if uploaded_file:
        # Set processing state
        set_processing(True)
        update_progress(0, "Initializing video processing...")
        st.session_state.current_source = 'video'  # Track source type
        
        # Store uploaded file info
        st.session_state.uploaded_video_file = uploaded_file
        
        # Create result queue for thread communication
        st.session_state.result_queue = queue.Queue()
        
        # Save uploaded file to temporary location
        try:
            # Create temporary file
            temp_dir = tempfile.mkdtemp()
            temp_file_path = os.path.join(temp_dir, uploaded_file.name)
            
            # Write uploaded file to temporary location
            with open(temp_file_path, 'wb') as f:
                f.write(uploaded_file.getbuffer())
            
            # Start processing in background thread
            start_video_processing(
                temp_file_path,
                uploaded_file.name,
                st.session_state.result_queue,
                include_translation
            )
            
            return True
            
        except Exception as e:
            st.error(f"❌ Error saving uploaded file: {e}")
            set_processing(False)
            return False
    else:
        st.error("❌ No video file uploaded. Please select a video file to process.")
        return False


def get_supported_video_formats():
    """Get list of supported video formats"""
    return {
        'mp4': 'MP4 - Most common format',
        'avi': 'AVI - Audio Video Interleave',
        'mov': 'MOV - QuickTime format',
        'mkv': 'MKV - Matroska format',
        'wmv': 'WMV - Windows Media Video',
        'flv': 'FLV - Flash Video',
        'webm': 'WebM - Web video format',
        '3gp': '3GP - Mobile video format'
    }
