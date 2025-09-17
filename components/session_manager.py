"""
Session State Management Component
Handles initialization and management of Streamlit session state
"""

import streamlit as st


def initialize_session_state():
    """Initialize all session state variables"""
    if 'processed_files' not in st.session_state:
        st.session_state.processed_files = []
    if 'processing' not in st.session_state:
        st.session_state.processing = False
    if 'current_progress' not in st.session_state:
        st.session_state.current_progress = 0
    if 'progress' not in st.session_state:
        st.session_state.progress = 0.0
    if 'progress_text' not in st.session_state:
        st.session_state.progress_text = ""
    # Initialize result queue if not exists
    if 'result_queue' not in st.session_state:
        import queue
        st.session_state.result_queue = None


def reset_processing_state():
    """Reset processing-related session state"""
    st.session_state.processing = False
    st.session_state.current_progress = 0
    st.session_state.progress_text = ""


def reset_all_state():
    """Reset all session state to initial values"""
    st.session_state.processed_files = []
    st.session_state.processing = False
    st.session_state.current_progress = 0
    st.session_state.progress_text = ""


def add_processed_file(file_info):
    """Add a processed file to the session state"""
    st.session_state.processed_files.append(file_info)


def get_processed_files():
    """Get list of processed files"""
    return st.session_state.processed_files


def is_processing():
    """Check if currently processing"""
    return st.session_state.processing


def set_processing(processing):
    """Set processing state"""
    st.session_state.processing = processing
    if not processing:
        # Reset progress when stopping processing
        st.session_state.progress = 0.0
        st.session_state.current_progress = 0


def update_progress(progress, text):
    """Update progress state"""
    # Normalize progress to 0-100 scale for internal storage
    if progress <= 1.0:
        # Convert fractional (0-1) to percentage (0-100)
        progress_percent = progress * 100
    else:
        # Already in percentage format
        progress_percent = progress
    
    # Ensure within bounds
    progress_percent = max(0, min(100, progress_percent))
    
    st.session_state.current_progress = progress_percent
    st.session_state.progress = progress_percent / 100.0  # st.progress expects 0-1 range
    st.session_state.progress_text = text


def get_progress():
    """Get current progress state"""
    return st.session_state.current_progress, st.session_state.progress_text


def get_cache_info():
    """Get cache information"""
    # Initialize cache info if not exists
    if 'cache_info' not in st.session_state:
        st.session_state.cache_info = {
            'total_size_mb': 0,
            'file_count': 0,
            'last_cleanup': None
        }
    return st.session_state.cache_info


def clear_cache():
    """Clear cache and reset cache info"""
    import os
    import shutil
    
    downloads_dir = os.path.join(os.getcwd(), "downloads")
    
    try:
        if os.path.exists(downloads_dir):
            shutil.rmtree(downloads_dir)
            os.makedirs(downloads_dir, exist_ok=True)
        
        # Reset cache info
        st.session_state.cache_info = {
            'total_size_mb': 0,
            'file_count': 0,
            'last_cleanup': "Just now"
        }
        
        return True
    except Exception as e:
        return False


def reset_session():
    """Complete session reset - alias for reset_all_state"""
    reset_all_state()
    
    # Also reset cache info and other session variables
    st.session_state.cache_info = {
        'total_size_mb': 0,
        'file_count': 0,
        'last_cleanup': None
    }
