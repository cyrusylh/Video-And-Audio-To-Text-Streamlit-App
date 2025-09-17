"""
Results Component
Handles display of processing results, downloads, and file management
"""

import streamlit as st
import os
import zipfile
from datetime import datetime


def render_results_section():
    """Render the results section after processing completion"""
    if getattr(st.session_state, 'show_results', False):
        if hasattr(st.session_state, 'processing_result'):
            result = st.session_state.processing_result
            
            st.subheader("🎉 Processing Results")
            
            # Result summary
            _render_result_summary(result)
            
            # File downloads
            _render_download_section(result)
            
            # Processing statistics
            _render_processing_stats(result)
            
            # Actions
            _render_result_actions()


def _render_result_summary(result):
    """Render processing result summary"""
    if result.get('status') == 'success':
        st.success("✅ Processing completed successfully!")
        
        # Basic info
        col_sum1, col_sum2, col_sum3 = st.columns(3)
        
        with col_sum1:
            source_type = st.session_state.get('current_source', 'unknown')
            st.metric("📝 Source Type", source_type.title())
        
        with col_sum2:
            if 'project_folder' in result:
                folder_name = os.path.basename(result['project_folder'])
                st.metric("📁 Project Folder", folder_name)
        
        with col_sum3:
            if 'processing_time' in result:
                processing_time = result['processing_time']
                st.metric("⏱️ Processing Time", f"{processing_time:.1f}s")


def _render_download_section(result):
    """Render file download section"""
    st.subheader("📥 Download Files")
    
    if 'project_folder' in result and os.path.exists(result['project_folder']):
        project_folder = result['project_folder']
        
        # List available files
        files = _get_downloadable_files(project_folder)
        
        if files:
            # Individual file downloads
            _render_individual_downloads(files, project_folder)
            
            # Bulk download option
            _render_bulk_download(project_folder)
        else:
            st.warning("⚠️ No files found in the project folder.")


def _get_downloadable_files(project_folder):
    """Get list of downloadable files from project folder"""
    files = []
    
    if os.path.exists(project_folder):
        for root, dirs, filenames in os.walk(project_folder):
            for filename in filenames:
                if filename.endswith(('.txt', '.mp3', '.wav')):
                    file_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(file_path, project_folder)
                    files.append({
                        'name': filename,
                        'path': file_path,
                        'relative_path': rel_path,
                        'size': os.path.getsize(file_path)
                    })
    
    return files


def _render_individual_downloads(files, project_folder):
    """Render individual file download buttons"""
    st.markdown("**📄 Individual Files:**")
    
    for file_info in files:
        col_file1, col_file2, col_file3 = st.columns([2, 1, 1])
        
        with col_file1:
            file_size_mb = file_info['size'] / (1024 * 1024)
            st.text(f"📄 {file_info['name']} ({file_size_mb:.2f} MB)")
        
        with col_file2:
            file_type = _get_file_type_icon(file_info['name'])
            st.text(file_type)
        
        with col_file3:
            # Download button
            try:
                with open(file_info['path'], 'rb') as file:
                    file_data = file.read()
                
                st.download_button(
                    label="⬇️ Download",
                    data=file_data,
                    file_name=file_info['name'],
                    key=f"download_{file_info['name']}"
                )
            except Exception as e:
                st.error(f"❌ Error reading file: {e}")


def _get_file_type_icon(filename):
    """Get file type icon based on extension"""
    ext = filename.lower().split('.')[-1]
    
    icons = {
        'txt': '📝 Text',
        'mp3': '🎵 Audio',
        'wav': '🎵 Audio',
        'mp4': '🎬 Video',
        'm4a': '🎵 Audio'
    }
    
    return icons.get(ext, '📄 File')


def _render_bulk_download(project_folder):
    """Render bulk download option"""
    st.markdown("**📦 Bulk Download:**")
    
    col_bulk1, col_bulk2 = st.columns([3, 1])
    
    with col_bulk1:
        st.text("Download all files as a ZIP archive")
    
    with col_bulk2:
        if st.button("📦 Download ZIP", use_container_width=True):
            zip_data = _create_project_zip(project_folder)
            if zip_data:
                folder_name = os.path.basename(project_folder)
                st.download_button(
                    label="⬇️ Download ZIP",
                    data=zip_data,
                    file_name=f"{folder_name}.zip",
                    mime="application/zip",
                    key="download_zip"
                )


def _create_project_zip(project_folder):
    """Create ZIP file of project folder"""
    try:
        import io
        
        zip_buffer = io.BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            for root, dirs, files in os.walk(project_folder):
                for file in files:
                    file_path = os.path.join(root, file)
                    arc_name = os.path.relpath(file_path, project_folder)
                    zip_file.write(file_path, arc_name)
        
        zip_buffer.seek(0)
        return zip_buffer.read()
    
    except Exception as e:
        st.error(f"❌ Error creating ZIP file: {e}")
        return None


def _render_processing_stats(result):
    """Render processing statistics"""
    if 'stats' in result:
        st.subheader("📊 Processing Statistics")
        
        stats = result['stats']
        
        col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
        
        with col_stat1:
            chunks_processed = stats.get('chunks_processed', 0)
            st.metric("🔢 Chunks Processed", chunks_processed)
        
        with col_stat2:
            total_duration = stats.get('total_duration', 0)
            st.metric("⏱️ Total Duration", f"{total_duration:.1f}s")
        
        with col_stat3:
            words_transcribed = stats.get('words_transcribed', 0)
            st.metric("📝 Words Transcribed", words_transcribed)
        
        with col_stat4:
            translation_included = stats.get('translation_included', False)
            st.metric("🌐 Translation", "✅" if translation_included else "❌")


def _render_result_actions():
    """Render action buttons for results"""
    st.subheader("🎯 Actions")
    
    col_act1, col_act2, col_act3 = st.columns(3)
    
    with col_act1:
        if st.button("🔄 Process Another", use_container_width=True):
            _reset_for_new_processing()
    
    with col_act2:
        if st.button("📁 Open Folder", use_container_width=True):
            _open_project_folder()
    
    with col_act3:
        if st.button("🗑️ Clear Results", use_container_width=True):
            _clear_results()


def _reset_for_new_processing():
    """Reset session state for new processing"""
    from .session_manager import reset_session
    
    # Keep some settings but reset processing state
    settings_to_keep = {
        'cache_info': st.session_state.get('cache_info', {}),
        'settings': st.session_state.get('settings', {})
    }
    
    reset_session()
    
    # Restore settings
    for key, value in settings_to_keep.items():
        st.session_state[key] = value
    
    st.rerun()


def _open_project_folder():
    """Open project folder in file explorer"""
    if hasattr(st.session_state, 'processing_result'):
        result = st.session_state.processing_result
        
        if 'project_folder' in result and os.path.exists(result['project_folder']):
            import subprocess
            import platform
            
            try:
                if platform.system() == "Darwin":  # macOS
                    subprocess.run(["open", result['project_folder']])
                elif platform.system() == "Windows":  # Windows
                    subprocess.run(["explorer", result['project_folder']])
                else:  # Linux
                    subprocess.run(["xdg-open", result['project_folder']])
                
                st.success("📁 Project folder opened!")
            except Exception as e:
                st.error(f"❌ Could not open folder: {e}")
        else:
            st.error("❌ Project folder not found")


def _clear_results():
    """Clear processing results"""
    # Remove result-related session state
    keys_to_remove = [
        'show_results', 'processing_result', 'processing_error',
        'current_source', 'uploaded_audio_file', 'result_queue'
    ]
    
    for key in keys_to_remove:
        if hasattr(st.session_state, key):
            delattr(st.session_state, key)
    
    st.success("🗑️ Results cleared!")
    st.rerun()


def render_error_section():
    """Render error section if processing failed"""
    if hasattr(st.session_state, 'processing_error') and st.session_state.processing_error:
        st.subheader("❌ Processing Error")
        
        error_msg = st.session_state.processing_error
        st.error(f"**Error:** {error_msg}")
        
        # Error actions
        col_err1, col_err2 = st.columns(2)
        
        with col_err1:
            if st.button("🔄 Try Again", use_container_width=True):
                delattr(st.session_state, 'processing_error')
                st.rerun()
        
        with col_err2:
            if st.button("🗑️ Clear Error", use_container_width=True):
                delattr(st.session_state, 'processing_error')
                st.rerun()
