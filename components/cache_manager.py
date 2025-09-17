"""
Cache Manager Component
Handles display and management of cached processed files
"""

import streamlit as st
import os
import shutil
from datetime import datetime
from pathlib import Path


def render_cache_section():
    """Render the cache management section"""
    st.markdown("---")
    st.subheader("📦 Cached Results")
    st.markdown("Previously processed files available for re-download")
    
    # Get cache information
    cache_files = get_cached_files()
    
    if not cache_files:
        st.info("No cached files available. Process some videos or audio files to see them here!")
        return
    
    # Display cache summary
    total_size_mb = sum(file_info['size_mb'] for file_info in cache_files)
    st.metric("Total Cache Size", f"{total_size_mb:.1f} MB", f"{len(cache_files)} files")
    
    # Cache controls
    col1, col2 = st.columns([3, 1])
    
    with col2:
        if st.button("🗑️ Clear All Cache", type="secondary", use_container_width=True):
            if clear_all_cache():
                st.success("Cache cleared successfully!")
                st.rerun()
            else:
                st.error("Failed to clear cache")
    
    # Display cached files
    for i, file_info in enumerate(cache_files):
        render_cache_item(file_info, i)


def get_cached_files():
    """Get list of cached files with metadata"""
    downloads_dir = os.path.join(os.getcwd(), "downloads")
    
    if not os.path.exists(downloads_dir):
        return []
    
    cache_files = []
    
    try:
        for item in os.listdir(downloads_dir):
            item_path = os.path.join(downloads_dir, item)
            
            # Skip hidden files and non-zip files for the main list
            if item.startswith('.'):
                continue
                
            # Look for zip files (main downloadable results)
            if item.endswith('.zip'):
                file_info = extract_file_info(item_path, item)
                if file_info:
                    cache_files.append(file_info)
    
    except Exception as e:
        st.error(f"Error reading cache: {e}")
        return []
    
    # Sort by creation date (newest first)
    cache_files.sort(key=lambda x: x['created'], reverse=True)
    return cache_files


def extract_file_info(file_path, filename):
    """Extract metadata from cached file"""
    try:
        stat = os.stat(file_path)
        size_mb = stat.st_size / (1024 * 1024)
        created = datetime.fromtimestamp(stat.st_ctime)
        modified = datetime.fromtimestamp(stat.st_mtime)
        
        # Parse filename to extract project info
        project_name = filename.replace('.zip', '')
        
        # Try to determine content type from filename
        content_type = "Unknown"
        if "youtube" in filename.lower() or any(term in filename.lower() for term in ["video", "Small_Talk", "Dreams"]):
            content_type = "YouTube Video"
        elif "audio" in filename.lower():
            content_type = "Audio File"
        elif "original" in filename.lower():
            content_type = "Uploaded File"
        
        # Check if project folder exists for additional info
        project_folder = file_path.replace('.zip', '')
        has_transcripts = False
        transcript_languages = []
        
        if os.path.exists(project_folder):
            transcripts_dir = os.path.join(project_folder, 'transcripts')
            if os.path.exists(transcripts_dir):
                has_transcripts = True
                for transcript_file in os.listdir(transcripts_dir):
                    if transcript_file.endswith('_english.txt'):
                        transcript_languages.append('English')
                    elif transcript_file.endswith('_chinese.txt'):
                        transcript_languages.append('Chinese')
        
        return {
            'filename': filename,
            'filepath': file_path,
            'project_name': project_name,
            'content_type': content_type,
            'size_mb': size_mb,
            'created': created,
            'modified': modified,
            'has_transcripts': has_transcripts,
            'languages': transcript_languages,
            'project_folder': project_folder if os.path.exists(project_folder) else None
        }
        
    except Exception as e:
        print(f"Error extracting file info for {filename}: {e}")
        return None


def render_cache_item(file_info, index):
    """Render a single cache item"""
    with st.expander(f"📁 {file_info['project_name']}", expanded=False):
        # File information
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            st.write(f"**Type:** {file_info['content_type']}")
            st.write(f"**Size:** {file_info['size_mb']:.1f} MB")
            st.write(f"**Created:** {file_info['created'].strftime('%Y-%m-%d %H:%M')}")
            
            if file_info['has_transcripts']:
                languages_str = ", ".join(file_info['languages'])
                st.write(f"**Languages:** {languages_str}")
        
        with col2:
            # Download button
            if st.button(f"⬇️ Download", key=f"download_{index}", use_container_width=True):
                download_cached_file(file_info)
        
        with col3:
            # Delete button
            if st.button(f"🗑️ Delete", key=f"delete_{index}", type="secondary", use_container_width=True):
                if delete_cached_file(file_info):
                    st.success(f"Deleted {file_info['filename']}")
                    st.rerun()
                else:
                    st.error("Failed to delete file")
        
        # Preview button for transcripts
        if file_info['has_transcripts'] and file_info['project_folder']:
            if st.button(f"👁️ Preview Transcripts", key=f"preview_{index}", use_container_width=True):
                preview_transcripts(file_info)


def download_cached_file(file_info):
    """Handle download of cached file"""
    try:
        with open(file_info['filepath'], 'rb') as f:
            file_data = f.read()
        
        st.download_button(
            label=f"⬇️ Download {file_info['filename']}",
            data=file_data,
            file_name=file_info['filename'],
            mime="application/zip",
            key=f"dl_btn_{file_info['filename']}"
        )
        
    except Exception as e:
        st.error(f"Error downloading file: {e}")


def delete_cached_file(file_info):
    """Delete a cached file and its folder"""
    try:
        # Delete the zip file
        if os.path.exists(file_info['filepath']):
            os.remove(file_info['filepath'])
        
        # Delete the project folder if it exists
        if file_info['project_folder'] and os.path.exists(file_info['project_folder']):
            shutil.rmtree(file_info['project_folder'])
        
        return True
        
    except Exception as e:
        print(f"Error deleting cached file: {e}")
        return False


def clear_all_cache():
    """Clear all cached files"""
    try:
        downloads_dir = os.path.join(os.getcwd(), "downloads")
        
        if os.path.exists(downloads_dir):
            shutil.rmtree(downloads_dir)
            os.makedirs(downloads_dir, exist_ok=True)
        
        return True
        
    except Exception as e:
        print(f"Error clearing cache: {e}")
        return False


def preview_transcripts(file_info):
    """Preview transcript content"""
    if not file_info['project_folder'] or not os.path.exists(file_info['project_folder']):
        st.error("Project folder not found")
        return
    
    transcripts_dir = os.path.join(file_info['project_folder'], 'transcripts')
    
    if not os.path.exists(transcripts_dir):
        st.error("Transcripts folder not found")
        return
    
    # Find transcript files
    transcript_files = []
    for file in os.listdir(transcripts_dir):
        if file.endswith('.txt'):
            transcript_files.append(file)
    
    if not transcript_files:
        st.warning("No transcript files found")
        return
    
    # Display transcripts
    for transcript_file in transcript_files:
        file_path = os.path.join(transcripts_dir, transcript_file)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Determine language from filename
            if '_english.txt' in transcript_file:
                language = "🇺🇸 English"
            elif '_chinese.txt' in transcript_file:
                language = "🇹🇼 Traditional Chinese"
            else:
                language = transcript_file
            
            with st.expander(f"{language} Transcript", expanded=False):
                # Show first 500 characters as preview
                preview = content[:500]
                if len(content) > 500:
                    preview += "..."
                
                st.text_area(
                    f"Preview ({len(content)} characters)",
                    value=preview,
                    height=200,
                    disabled=True
                )
                
                # Download individual transcript
                st.download_button(
                    label=f"⬇️ Download {language} Transcript",
                    data=content.encode('utf-8'),
                    file_name=transcript_file,
                    mime="text/plain"
                )
                
        except Exception as e:
            st.error(f"Error reading {transcript_file}: {e}")


def get_cache_statistics():
    """Get cache statistics"""
    cache_files = get_cached_files()
    
    total_size = sum(file_info['size_mb'] for file_info in cache_files)
    file_count = len(cache_files)
    
    # Count by type
    type_counts = {}
    for file_info in cache_files:
        content_type = file_info['content_type']
        type_counts[content_type] = type_counts.get(content_type, 0) + 1
    
    return {
        'total_size_mb': total_size,
        'file_count': file_count,
        'type_counts': type_counts,
        'files': cache_files
    }
