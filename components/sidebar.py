"""
Sidebar Component
Handles the sidebar with instructions, tips, and cache management
"""

import streamlit as st
import os
import shutil
from .session_manager import reset_all_state, get_processed_files


def render_sidebar():
    """Render the complete sidebar with all sections"""
    with st.sidebar:
        _render_instructions()
        _render_recommended_types()
        _render_features()
        _render_cache_management()
        _render_status()


def _render_instructions():
    """Render instructions section"""
    st.header("📋 Instructions")
    st.markdown("""
    **YouTube Videos:**
    1. **Paste YouTube URL** in the input field
    2. **Click Convert** to start processing
    3. **Wait for completion** (progress bar will show status)
    
    **Audio Files:**
    1. **Upload audio file** using the file uploader
    2. **Click Process Audio** to start transcription
    3. **Download results** when complete
    
    **📥 What you get:**
    - 🇬🇧 **English transcript** with enhanced punctuation
    - 🇹🇼 **Traditional Chinese translation**
    - 🎵 **Original audio files** preserved
    - 📦 **Complete ZIP archive** with organized folders
    - 📄 **Metadata** including source information and processing details
    
    **💡 Tips for best results:**
    - Use content with clear speech (interviews, tutorials, podcasts)
    - Avoid music videos or content with loud background music
    - Large files are automatically processed in 300-second chunks for accuracy
    """)


def _render_recommended_types():
    """Render recommended content types section"""
    st.header("🎯 Recommended Content Types")
    st.markdown("""
    ✅ **Good for transcription:**
    - Educational content & tutorials
    - Interviews & podcasts
    - Presentations & talks
    - News broadcasts
    - Audiobooks & lectures
    
    ❌ **Avoid:**
    - Music videos or songs
    - Content with loud background music
    - Multiple speakers talking simultaneously
    - Low audio quality recordings
    """)


def _render_features():
    """Render features section"""
    st.header("ℹ️ Features")
    st.markdown("""
    - 🎯 **Dual Input Support**: YouTube URLs and direct audio uploads
    - 🔄 **Automatic Fallback**: Multiple download strategies for reliability
    - 📊 **Real-time Progress**: Live progress tracking during processing
    - 🗂️ **Audio Chunking**: Intelligent splitting for large files (>5 minutes)
    - 📝 **Enhanced Text Processing**: AI-powered punctuation restoration
    - 🌐 **Translation**: Automatic Traditional Chinese translation
    - 📁 **Organized Output**: Structured project folders with all assets
    - 🧹 **Cache Management**: Easy cleanup and storage management
    - ⚡ **Fast Processing**: Optimized pipeline for speed and accuracy
    """)


def _render_cache_management():
    """Render cache management section"""
    st.header("🧹 Cache Management")
    
    # Clear cache button
    if st.button("Clear All Cache", type="secondary", use_container_width=True):
        clear_cache()
    
    # Show cache info
    downloads_dir = os.path.join(os.getcwd(), "downloads")
    if os.path.exists(downloads_dir):
        try:
            # Count files and folders
            total_files = 0
            total_folders = 0
            total_size = 0
            
            for root, dirs, files in os.walk(downloads_dir):
                total_folders += len(dirs)
                total_files += len(files)
                for file in files:
                    try:
                        file_path = os.path.join(root, file)
                        total_size += os.path.getsize(file_path)
                    except:
                        pass
            
            # Convert size to readable format
            size_mb = total_size / (1024 * 1024)
            
            if total_files > 0:
                st.caption(f"📁 {total_folders} folders, {total_files} files ({size_mb:.1f} MB)")
            else:
                st.caption("📁 Cache is empty")
                
        except Exception:
            st.caption("📁 Unable to read cache info")
    else:
        st.caption("📁 No cache directory")


def _render_status():
    """Render processing status"""
    processed_files = get_processed_files()
    if processed_files:
        st.header("📊 Session Status")
        st.info(f"📄 {len(processed_files)} files processed this session")
        
        # Show recent files
        if len(processed_files) > 0:
            recent_file = processed_files[-1]
            st.caption(f"🕒 Latest: {recent_file.get('title', 'Unknown')[:30]}...")


def clear_cache():
    """Clear all cached files and reset session state"""
    downloads_dir = os.path.join(os.getcwd(), "downloads")
    if os.path.exists(downloads_dir):
        try:
            # Count files before deletion
            file_count = 0
            for root, dirs, files in os.walk(downloads_dir):
                file_count += len(files)
            
            shutil.rmtree(downloads_dir)
            st.success(f"✅ Cache cleared successfully! Removed {file_count} files and all project folders.")
        except Exception as e:
            st.error(f"❌ Error clearing cache: {str(e)}")
    else:
        st.info("ℹ️ Cache is already empty.")
    
    # Reset session state
    reset_all_state()
