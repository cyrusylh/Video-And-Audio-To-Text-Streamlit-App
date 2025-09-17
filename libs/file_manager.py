"""
File Management Module
Handles file organization, ZIP creation, and metadata management
"""

import os
import zipfile
import shutil
import re
from datetime import datetime


def create_project_structure(project_name, base_dir="downloads"):
    """
    Create organized project folder structure
    Returns: project_dir, audio_dir, transcripts_dir
    """
    project_dir = os.path.join(base_dir, project_name)
    audio_dir = os.path.join(project_dir, "audio")
    transcripts_dir = os.path.join(project_dir, "transcripts")
    
    # Create all directories
    os.makedirs(project_dir, exist_ok=True)
    os.makedirs(audio_dir, exist_ok=True)
    os.makedirs(transcripts_dir, exist_ok=True)
    
    return project_dir, audio_dir, transcripts_dir


def create_safe_filename(title, max_length=50):
    """
    Create a safe filename from video title
    """
    # Remove special characters and replace with underscores
    safe_title = re.sub(r'[^\w\s-]', '', title)
    safe_title = re.sub(r'[-\s]+', '_', safe_title)
    
    # Limit length
    if len(safe_title) > max_length:
        safe_title = safe_title[:max_length]
    
    return safe_title


def create_metadata_header(video_info, video_url):
    """
    Create metadata header for document files
    """
    return f"""YouTube Video Information:
Title: {video_info.get('title', 'Unknown Video')}
URL: {video_url}
Video ID: {video_info.get('id', 'unknown_id')}
Processed: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Duration: {video_info.get('duration', 'Unknown')}

{'='*60}

"""


def save_transcript_file(filepath, metadata_header, content_header, content):
    """
    Save transcript file with metadata and content
    """
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(metadata_header)
        f.write(content_header)
        f.write(content)
    
    return filepath


def create_zip_archive(project_dir, zip_path):
    """
    Create ZIP archive from project directory
    """
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # Add all files in the project directory
        for root, dirs, files in os.walk(project_dir):
            for file in files:
                file_path = os.path.join(root, file)
                # Create relative path for the archive
                arcname = os.path.relpath(file_path, os.path.dirname(project_dir))
                zipf.write(file_path, arcname)
    
    return zip_path


def cleanup_temp_files(file_list, keep_original=True, original_file=None):
    """
    Clean up temporary files while optionally keeping the original
    """
    cleaned_count = 0
    
    for file_path in file_list:
        try:
            # Skip the original file if we want to keep it
            if keep_original and original_file and file_path == original_file:
                continue
                
            if os.path.exists(file_path):
                os.remove(file_path)
                cleaned_count += 1
        except Exception as e:
            print(f"Warning: Failed to remove {file_path}: {str(e)}")
    
    return cleaned_count


def get_file_info(filepath):
    """
    Get basic information about a file
    """
    try:
        stat_info = os.stat(filepath)
        return {
            'size_bytes': stat_info.st_size,
            'size_mb': round(stat_info.st_size / (1024 * 1024), 2),
            'created': datetime.fromtimestamp(stat_info.st_ctime).strftime("%Y-%m-%d %H:%M:%S"),
            'modified': datetime.fromtimestamp(stat_info.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
            'exists': True
        }
    except Exception as e:
        return {
            'exists': False,
            'error': str(e)
        }


def organize_files_by_type(directory):
    """
    Organize files in a directory by type
    """
    file_types = {
        'audio': ['.mp3', '.mp4', '.wav', '.m4a', '.webm', '.opus'],
        'text': ['.txt', '.md', '.rtf'],
        'archive': ['.zip', '.rar', '.7z', '.tar'],
        'other': []
    }
    
    organized = {category: [] for category in file_types.keys()}
    
    try:
        for filename in os.listdir(directory):
            filepath = os.path.join(directory, filename)
            if os.path.isfile(filepath):
                file_ext = os.path.splitext(filename)[1].lower()
                
                categorized = False
                for category, extensions in file_types.items():
                    if category != 'other' and file_ext in extensions:
                        organized[category].append({
                            'name': filename,
                            'path': filepath,
                            'size': os.path.getsize(filepath)
                        })
                        categorized = True
                        break
                
                if not categorized:
                    organized['other'].append({
                        'name': filename,
                        'path': filepath,
                        'size': os.path.getsize(filepath)
                    })
    
    except Exception as e:
        print(f"Error organizing files: {str(e)}")
    
    return organized


def clear_directory(directory, exclude_patterns=None):
    """
    Clear all files and subdirectories in a directory
    exclude_patterns: list of patterns to exclude from deletion
    """
    if not os.path.exists(directory):
        return 0, 0
    
    files_removed = 0
    dirs_removed = 0
    exclude_patterns = exclude_patterns or []
    
    try:
        for root, dirs, files in os.walk(directory, topdown=False):
            # Remove files
            for file in files:
                filepath = os.path.join(root, file)
                
                # Check if file should be excluded
                exclude_file = False
                for pattern in exclude_patterns:
                    if pattern in filepath:
                        exclude_file = True
                        break
                
                if not exclude_file:
                    try:
                        os.remove(filepath)
                        files_removed += 1
                    except Exception as e:
                        print(f"Failed to remove file {filepath}: {str(e)}")
            
            # Remove empty directories
            for dir_name in dirs:
                dirpath = os.path.join(root, dir_name)
                try:
                    if not os.listdir(dirpath):  # Only remove if empty
                        os.rmdir(dirpath)
                        dirs_removed += 1
                except Exception as e:
                    print(f"Failed to remove directory {dirpath}: {str(e)}")
    
    except Exception as e:
        print(f"Error clearing directory: {str(e)}")
    
    return files_removed, dirs_removed


def backup_file(filepath, backup_dir=None):
    """
    Create a backup copy of a file
    """
    if not os.path.exists(filepath):
        return None, "Source file does not exist"
    
    if backup_dir is None:
        backup_dir = os.path.dirname(filepath)
    
    os.makedirs(backup_dir, exist_ok=True)
    
    # Create backup filename with timestamp
    filename = os.path.basename(filepath)
    name, ext = os.path.splitext(filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"{name}_backup_{timestamp}{ext}"
    backup_path = os.path.join(backup_dir, backup_filename)
    
    try:
        shutil.copy2(filepath, backup_path)
        return backup_path, None
    except Exception as e:
        return None, f"Backup failed: {str(e)}"
