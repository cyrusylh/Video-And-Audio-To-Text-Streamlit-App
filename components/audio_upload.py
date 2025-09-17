"""
Audio Upload Component
Handles audio file uploads, validation, and processing initiation
"""

import streamlit as st
import queue
from .session_manager import set_processing, update_progress
from .workers import start_audio_processing


def render_audio_upload_section():
    """Render the audio upload section"""
    st.subheader("🎵 Audio File Upload")
    
    # File uploader
    uploaded_file = st.file_uploader(
        "Upload an audio file:",
        type=['mp3', 'wav', 'mp4', 'm4a', 'flac', 'aac', 'ogg', 'wma'],
        help="Supported formats: MP3, WAV, MP4, M4A, FLAC, AAC, OGG, WMA. Large files are automatically chunked for processing."
    )
    
    # Processing information
    _render_audio_processing_info()
    
    # Translation settings
    include_translation = _render_audio_translation_options()
    
    # Process button
    process_clicked = _render_process_button(uploaded_file)
    
    return uploaded_file, include_translation, process_clicked


def _render_audio_processing_info():
    """Render audio processing information"""
    st.info("""
    **🔄 Audio Processing Method:**
    - Large audio files are automatically split into 5-minute (300s) chunks
    - Each chunk is processed separately for optimal accuracy
    - All transcriptions are combined into a single document
    - Supports multiple audio formats and quality levels
    - Text is enhanced with AI-powered punctuation restoration
    - Automatic translation to Traditional Chinese included
    - Process audio files of any length!
    """)


def _render_audio_translation_options():
    """Render translation options for audio"""
    st.subheader("🌐 Translation Options")
    include_translation = st.checkbox(
        "Include Traditional Chinese translation",
        value=True,
        key="audio_translation",
        help="Automatically translate the English transcription to Traditional Chinese"
    )
    return include_translation


def _render_process_button(uploaded_file):
    """Render the process button"""
    col_btn1, col_btn2 = st.columns([1, 3])
    
    with col_btn1:
        process_clicked = st.button(
            "🎵 Process",
            type="primary",
            disabled=st.session_state.processing or not uploaded_file,
            use_container_width=True,
            key="audio_process_btn"
        )
    
    return process_clicked


def render_audio_file_info(uploaded_file):
    """Render information about the uploaded audio file"""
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
            st.metric("🎵 Format", uploaded_file.type.split('/')[-1].upper())
        
        # Processing estimate
        _render_processing_estimate(file_size_mb)


def _render_processing_estimate(file_size_mb):
    """Render processing time estimate"""
    # Rough estimate: 1MB ≈ 1 minute of audio ≈ 30-60 seconds processing time
    estimated_audio_minutes = file_size_mb
    estimated_processing_minutes = estimated_audio_minutes * 0.5  # Conservative estimate
    
    if estimated_processing_minutes < 1:
        estimate_text = "< 1 minute"
    elif estimated_processing_minutes < 60:
        estimate_text = f"~{int(estimated_processing_minutes)} minutes"
    else:
        estimate_text = f"~{int(estimated_processing_minutes/60)} hours"
    
    st.info(f"⏱️ **Estimated processing time:** {estimate_text}")


def handle_audio_processing(uploaded_file, include_translation):
    """Handle audio file processing initiation"""
    if uploaded_file:
        import tempfile
        import os
        
        # Set processing state
        set_processing(True)
        update_progress(0, "Initializing audio processing...")
        st.session_state.current_source = 'audio'  # Track source type
        
        # Store uploaded file info
        st.session_state.uploaded_audio_file = uploaded_file
        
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
            start_audio_processing(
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
        st.error("❌ No audio file uploaded. Please select an audio file to process.")
        return False


def get_supported_formats():
    """Get list of supported audio formats"""
    return {
        'mp3': 'MP3 - Most common format',
        'wav': 'WAV - Uncompressed audio',
        'mp4': 'MP4 - Video files with audio',
        'm4a': 'M4A - Apple audio format',
        'flac': 'FLAC - Lossless compression',
        'aac': 'AAC - Advanced audio coding',
        'ogg': 'OGG - Open source format',
        'wma': 'WMA - Windows media audio'
    }
