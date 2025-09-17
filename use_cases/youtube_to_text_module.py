"""
YouTube to Text Converter - Main Processing Module
Refactored and organized version using modular library components
"""

import os
import tempfile
from datetime import datetime

# Import our organized library modules
from libs.youtube_downloader import download_youtube_audio, get_video_info
from libs.media_converter import convert_audio_to_wav
from libs.speech_transcriber import transcribe_audio_chunks
from libs.text_processor import post_process_text_with_punctuator
from libs.translator import translate_to_traditional_chinese
from libs.file_manager import (
    create_project_structure, 
    create_safe_filename, 
    create_metadata_header,
    save_transcript_file,
    create_zip_archive,
    cleanup_temp_files
)


def process_youtube_video_organized(video_url, progress_callback=None):
    """
    Main processing function with organized folder structure and ZIP output
    Returns: english_file_path, chinese_file_path, zip_file_path, project_folder_path, error
    """
    try:
        # Step 1: Validate and initialize
        if progress_callback:
            progress_callback(5, "Initializing YouTube connection...")
        
        if not _validate_youtube_url(video_url):
            raise Exception("Invalid YouTube URL format")
        
        # Step 2: Get video information
        if progress_callback:
            progress_callback(8, "Getting video information...")
        
        video_info = get_video_info(video_url)
        if not video_info:
            raise Exception("Failed to retrieve video information")
        
        # Step 3: Create project structure
        project_name = _create_project_name(video_info)
        project_dir, audio_dir, transcripts_dir = create_project_structure(project_name)
        
        if progress_callback:
            progress_callback(10, f"Created project folder: {project_name}")
        
        # Step 4: Download and process audio
        audio_file = _download_and_process_audio(video_url, audio_dir, progress_callback)
        
        # Step 5: Transcribe audio
        transcription = _transcribe_audio(audio_file, audio_dir, progress_callback)
        
        # Step 6: Post-process text
        processed_transcription = _post_process_text(transcription, progress_callback)
        
        # Step 7: Translate text
        translation = _translate_text(processed_transcription, progress_callback)
        
        # Step 8: Create output files
        english_file, chinese_file = _create_output_files(
            video_info, video_url, processed_transcription, translation, 
            transcripts_dir, project_name, progress_callback
        )
        
        # Step 9: Create ZIP archive
        zip_file = _create_final_archive(project_dir, project_name, progress_callback)
        
        if progress_callback:
            progress_callback(1.0, "Processing complete!")
        
        return english_file, chinese_file, zip_file, project_dir, None
        
    except Exception as e:
        return None, None, None, None, f"Error processing video: {str(e)}"


def process_youtube_video(video_url, progress_callback=None, max_duration=None, include_translation=True):
    """
    Legacy function for backward compatibility
    Returns: transcription, translation, video_title, error
    """
    try:
        if progress_callback:
            progress_callback(5, "Initializing YouTube connection...")
        
        if not _validate_youtube_url(video_url):
            raise Exception("Invalid YouTube URL format")
        
        # Create temporary directory for this process
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Download audio
            audio_file, video_title = download_youtube_audio(video_url, temp_dir)
            
            if progress_callback:
                progress_callback(40, "Converting and chunking audio...")
            
            # Convert to WAV and split into chunks
            wav_files = convert_audio_to_wav(audio_file, temp_dir, chunk_duration=300)
            
            if progress_callback:
                progress_callback(70, "Transcribing audio chunks...")
            
            # Transcribe all chunks
            transcription, error = transcribe_audio_chunks(wav_files, progress_callback)
            
            if error:
                return None, None, None, error
            
            # Post-process transcription
            if transcription:
                processed_transcription, process_error = post_process_text_with_punctuator(transcription, progress_callback)
                if not process_error:
                    transcription = processed_transcription
            
            # Translate if requested
            translation = None
            if include_translation and transcription:
                translation, translation_error = translate_to_traditional_chinese(transcription, progress_callback)
                if translation_error:
                    print(f"Warning: Translation failed - {translation_error}")
            
            if progress_callback:
                progress_callback(1.0, "Complete!")
            
            return transcription, translation, video_title, None
            
        finally:
            # Clean up temporary files
            cleanup_temp_files([audio_file] + wav_files if 'wav_files' in locals() else [])
            if os.path.exists(temp_dir):
                os.rmdir(temp_dir)
        
    except Exception as e:
        return None, None, None, f"Error processing video: {str(e)}"


# Private helper functions
def _validate_youtube_url(video_url):
    """Validate YouTube URL format"""
    return (video_url.startswith('https://www.youtube.com/') or 
            video_url.startswith('https://youtu.be/') or
            video_url.startswith('http://www.youtube.com/') or
            video_url.startswith('http://youtu.be/'))


def _create_project_name(video_info):
    """Create project name from video info with better ordering format"""
    safe_title = create_safe_filename(video_info.get('title', 'Unknown_Video'))
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}_{safe_title}"


def _download_and_process_audio(video_url, audio_dir, progress_callback):
    """Download audio to specified directory"""
    try:
        audio_file, _ = download_youtube_audio(video_url, audio_dir)
        return audio_file
    except Exception as e:
        raise Exception(f"Download failed: {str(e)}")


def _transcribe_audio(audio_file, audio_dir, progress_callback):
    """Convert and transcribe audio"""
    if progress_callback:
        progress_callback(40, "Converting and chunking audio...")
    
    try:
        wav_files = convert_audio_to_wav(audio_file, audio_dir, chunk_duration=300)
    except Exception as e:
        raise Exception(f"Audio conversion failed: {str(e)}")
    
    if progress_callback:
        progress_callback(70, "Transcribing audio chunks...")
    
    try:
        transcription, error = transcribe_audio_chunks(wav_files, progress_callback)
        
        # Clean up WAV chunk files (keep original audio)
        cleanup_temp_files(wav_files, keep_original=True, original_file=audio_file)
        
        if error:
            raise Exception(f"Transcription failed: {error}")
        
        return transcription
        
    except Exception as e:
        raise Exception(f"Transcription failed: {str(e)}")


def _post_process_text(transcription, progress_callback):
    """Post-process transcription text"""
    if transcription:
        try:
            processed_transcription, process_error = post_process_text_with_punctuator(transcription, progress_callback)
            if process_error:
                print(f"Warning: Post-processing failed - {process_error}")
                return transcription
            return processed_transcription
        except Exception as e:
            print(f"Warning: Post-processing failed - {str(e)}")
            return transcription
    return transcription


def _translate_text(transcription, progress_callback):
    """Translate text to Traditional Chinese"""
    translation = None
    if transcription:
        try:
            if progress_callback:
                progress_callback(90, "Translating to Traditional Chinese...")
            translation, translation_error = translate_to_traditional_chinese(transcription, progress_callback)
            if translation_error:
                print(f"Warning: Translation failed - {translation_error}")
                translation = "Translation failed. Please check your internet connection."
        except Exception as e:
            print(f"Warning: Translation failed - {str(e)}")
            translation = "Translation failed. Please check your internet connection."
    return translation


def _create_output_files(video_info, video_url, transcription, translation, transcripts_dir, project_name, progress_callback=None):
    """Create English and Chinese transcript files"""
    if progress_callback:
        progress_callback(95, "Creating document files...")
    
    # Create metadata header
    metadata_header = create_metadata_header(video_info, video_url)
    
    # Save English transcript
    english_filename = f"{project_name}_english.txt"
    english_file = os.path.join(transcripts_dir, english_filename)
    save_transcript_file(
        english_file, 
        metadata_header, 
        "ENGLISH TRANSCRIPT:\n\n", 
        transcription
    )
    
    # Save Chinese transcript
    chinese_filename = f"{project_name}_chinese.txt"
    chinese_file = os.path.join(transcripts_dir, chinese_filename)
    save_transcript_file(
        chinese_file, 
        metadata_header, 
        "中文翻譯 (Traditional Chinese Translation):\n\n", 
        translation if translation else "Translation not available"
    )
    
    return english_file, chinese_file


def _create_final_archive(project_dir, project_name, progress_callback):
    """Create final ZIP archive"""
    if progress_callback:
        progress_callback(97, "Creating ZIP archive...")
    
    zip_filename = f"{project_name}.zip"
    downloads_dir = os.path.dirname(project_dir)
    zip_path = os.path.join(downloads_dir, zip_filename)
    
    return create_zip_archive(project_dir, zip_path)


# Main function for testing
def main(video_url):
    """Main function for testing purposes"""
    transcription, translation, video_title, error = process_youtube_video(video_url)
    if error:
        print("Error:", error)
    else:
        print("Transcription:\n", transcription)
        if translation:
            print("\nTraditional Chinese Translation:\n", translation)


if __name__ == "__main__":
    # Test with a sample URL
    test_url = "https://www.youtube.com/watch?v=example"
    main(test_url)
