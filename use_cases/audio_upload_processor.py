"""
Audio Upload Processing Module
Handles direct audio file uploads with chunking for large files
"""

import os
import tempfile
from datetime import datetime
from pathlib import Path

# Import our organized library modules
from libs.media_converter import convert_audio_to_wav, get_audio_info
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


def process_uploaded_audio_organized(audio_file_path, original_filename=None, progress_callback=None):
    """
    Process uploaded audio file with organized folder structure and ZIP output
    Returns: english_file_path, chinese_file_path, zip_file_path, project_folder_path, error
    """
    try:
        # Step 1: Validate audio file
        if progress_callback:
            progress_callback(5, "Validating audio file...")
        
        if not os.path.exists(audio_file_path):
            raise Exception("Audio file not found")
        
        # Get audio information
        audio_info = get_audio_info(audio_file_path)
        if 'error' in audio_info:
            raise Exception(f"Invalid audio file: {audio_info['error']}")
        
        # Step 2: Create project information
        if progress_callback:
            progress_callback(8, "Creating project structure...")
        
        audio_metadata = _create_audio_metadata(audio_file_path, original_filename, audio_info)
        
        # Step 3: Create project structure
        project_name = _create_audio_project_name(original_filename or audio_file_path)
        project_dir, audio_dir, transcripts_dir = create_project_structure(project_name)
        
        if progress_callback:
            progress_callback(10, f"Created project folder: {project_name}")
        
        # Step 4: Copy original audio to project directory
        original_audio_path = _copy_original_audio(audio_file_path, audio_dir, original_filename)
        
        # Step 5: Process audio (chunk if needed) - 10-75%
        def audio_progress_callback(progress, text):
            # Map internal progress (0-100) to our range (10-75%)
            if progress <= 1.0:
                progress = progress * 100
            mapped_progress = 10 + (progress * 0.65)  # 65% of the total range
            if progress_callback:
                progress_callback(mapped_progress, text)
                
        transcription = _process_uploaded_audio(original_audio_path, audio_dir, audio_info, audio_progress_callback)
        
        # Step 6: Post-process text - 75-85%
        def text_progress_callback(progress, text):
            if progress <= 1.0:
                progress = progress * 100
            mapped_progress = 75 + (progress * 0.1)  # 10% of the total range
            if progress_callback:
                progress_callback(mapped_progress, text)
                
        processed_transcription = _post_process_text(transcription, text_progress_callback)
        
        # Step 7: Translate text - 85-95%
        def translate_progress_callback(progress, text):
            if progress <= 1.0:
                progress = progress * 100
            mapped_progress = 85 + (progress * 0.1)  # 10% of the total range
            if progress_callback:
                progress_callback(mapped_progress, text)
                
        translation = _translate_text(processed_transcription, translate_progress_callback)
        
        # Step 8: Create output files - 95-98%
        def file_progress_callback(progress, text):
            if progress <= 1.0:
                progress = progress * 100
            mapped_progress = 95 + (progress * 0.03)  # 3% of the total range
            if progress_callback:
                progress_callback(mapped_progress, text)
                
        english_file, chinese_file = _create_audio_output_files(
            audio_metadata, processed_transcription, translation, 
            transcripts_dir, project_name, file_progress_callback
        )
        
        # Step 9: Create ZIP archive - 98-100%
        def zip_progress_callback(progress, text):
            if progress <= 1.0:
                progress = progress * 100
            mapped_progress = 98 + (progress * 0.02)  # 2% of the total range
            if progress_callback:
                progress_callback(mapped_progress, text)
                
        zip_file = _create_final_archive(project_dir, project_name, zip_progress_callback)
        
        if progress_callback:
            progress_callback(100, "Audio processing complete!")
        
        return english_file, chinese_file, zip_file, project_dir, None
        
    except Exception as e:
        return None, None, None, None, f"Error processing audio: {str(e)}"


def process_uploaded_audio_simple(audio_file_path, original_filename=None, progress_callback=None, include_translation=True):
    """
    Simple audio processing without organized folder structure
    Returns: transcription, translation, audio_title, error
    """
    try:
        if progress_callback:
            progress_callback(5, "Validating audio file...")
        
        if not os.path.exists(audio_file_path):
            raise Exception("Audio file not found")
        
        # Get audio information
        audio_info = get_audio_info(audio_file_path)
        if 'error' in audio_info:
            raise Exception(f"Invalid audio file: {audio_info['error']}")
        
        # Create temporary directory for processing
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Copy audio to temp directory for processing
            temp_audio_path = _copy_to_temp(audio_file_path, temp_dir, original_filename)
            
            if progress_callback:
                progress_callback(20, "Converting and chunking audio...")
            
            # Convert to WAV and split into chunks if needed
            wav_files = convert_audio_to_wav(temp_audio_path, temp_dir, chunk_duration=300)
            
            if progress_callback:
                progress_callback(60, "Transcribing audio...")
            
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
                progress_callback(100, "Complete!")
            
            audio_title = original_filename or os.path.basename(audio_file_path)
            return transcription, translation, audio_title, None
            
        finally:
            # Clean up temporary files
            cleanup_temp_files(wav_files if 'wav_files' in locals() else [])
            if os.path.exists(temp_dir):
                import shutil
                shutil.rmtree(temp_dir)
        
    except Exception as e:
        return None, None, None, f"Error processing audio: {str(e)}"


# Private helper functions
def _create_audio_metadata(audio_file_path, original_filename, audio_info):
    """Create metadata for uploaded audio file"""
    filename = original_filename or os.path.basename(audio_file_path)
    file_size = os.path.getsize(audio_file_path)
    
    return {
        'original_filename': filename,
        'file_size_bytes': file_size,
        'file_size_mb': round(file_size / (1024 * 1024), 2),
        'duration_seconds': audio_info.get('duration_seconds', 0),
        'duration_formatted': _format_duration(audio_info.get('duration_seconds', 0)),
        'audio_format': audio_info.get('format', 'unknown'),
        'channels': audio_info.get('channels', 'unknown'),
        'sample_rate': audio_info.get('frame_rate', 'unknown'),
        'upload_time': datetime.now().isoformat()
    }


def _create_audio_project_name(filename):
    """Create project name from audio filename"""
    # Extract filename without extension
    base_name = Path(filename).stem
    safe_title = create_safe_filename(base_name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}_{safe_title}"


def _copy_original_audio(source_path, audio_dir, original_filename=None):
    """Copy original audio file to project directory"""
    filename = original_filename or os.path.basename(source_path)
    # Handle filename safely - preserve extension
    name_part = Path(filename).stem  # filename without extension
    ext_part = Path(filename).suffix  # .mp3, .wav, etc.
    safe_name = create_safe_filename(name_part)  # make name safe
    safe_filename = f"original_{safe_name}{ext_part}"  # reconstruct with extension
    destination_path = os.path.join(audio_dir, safe_filename)
    
    import shutil
    shutil.copy2(source_path, destination_path)
    return destination_path


def _copy_to_temp(source_path, temp_dir, original_filename=None):
    """Copy audio file to temporary directory for processing"""
    filename = original_filename or os.path.basename(source_path)
    destination_path = os.path.join(temp_dir, filename)
    
    import shutil
    shutil.copy2(source_path, destination_path)
    return destination_path


def _process_uploaded_audio(audio_file_path, audio_dir, audio_info, progress_callback):
    """Process the uploaded audio file"""
    if progress_callback:
        progress_callback(5, "Converting and chunking audio...")
    
    try:
        # Check if file needs chunking
        duration = audio_info.get('duration_seconds', 0)
        chunk_duration = 300  # 5 minutes
        
        if duration > chunk_duration:
            if progress_callback:
                progress_callback(10, f"Large file detected ({_format_duration(duration)}), chunking into {chunk_duration}s segments...")
        
        wav_files = convert_audio_to_wav(audio_file_path, audio_dir, chunk_duration=chunk_duration)
        
    except Exception as e:
        raise Exception(f"Audio conversion failed: {str(e)}")
    
    if progress_callback:
        progress_callback(30, "Transcribing audio chunks...")
    
    try:
        # Create wrapper for transcription progress (30-95%)
        def transcribe_progress_callback(progress, text):
            if progress <= 1.0:
                progress = progress * 100
            mapped_progress = 30 + (progress * 0.65)
            progress_callback(mapped_progress, text)
            
        transcription, error = transcribe_audio_chunks(wav_files, transcribe_progress_callback)
        
        # Clean up WAV chunk files (keep original audio)
        cleanup_temp_files(wav_files, keep_original=True, original_file=audio_file_path)
        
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
                progress_callback(10, "Translating to Traditional Chinese...")
            
            # Create wrapper for translation progress (10-100%)
            def translate_progress_callback(progress, text):
                if progress <= 1.0:
                    progress = progress * 100
                mapped_progress = 10 + (progress * 0.9)
                progress_callback(mapped_progress, text)
                
            translation, translation_error = translate_to_traditional_chinese(transcription, translate_progress_callback)
            if translation_error:
                print(f"Warning: Translation failed - {translation_error}")
                translation = "Translation failed. Please check your internet connection."
        except Exception as e:
            print(f"Warning: Translation failed - {str(e)}")
            translation = "Translation failed. Please check your internet connection."
    return translation


def _create_audio_output_files(audio_metadata, transcription, translation, transcripts_dir, project_name, progress_callback=None):
    """Create English and Chinese transcript files for uploaded audio"""
    if progress_callback:
        progress_callback(20, "Creating document files...")
    
    # Create metadata header for uploaded audio
    metadata_header = _create_audio_metadata_header(audio_metadata)
    
    # Save English transcript
    english_filename = f"{project_name}_english.txt"
    english_file = os.path.join(transcripts_dir, english_filename)
    save_transcript_file(
        english_file, 
        metadata_header, 
        "ENGLISH TRANSCRIPT:\n\n", 
        transcription
    )
    
    if progress_callback:
        progress_callback(60, "Creating Chinese transcript...")
    
    # Save Chinese transcript
    chinese_filename = f"{project_name}_chinese.txt"
    chinese_file = os.path.join(transcripts_dir, chinese_filename)
    save_transcript_file(
        chinese_file, 
        metadata_header, 
        "中文翻譯 (Traditional Chinese Translation):\n\n", 
        translation if translation else "Translation not available"
    )
    
    if progress_callback:
        progress_callback(100, "Document files created successfully!")
    
    return english_file, chinese_file


def _create_audio_metadata_header(audio_metadata):
    """Create metadata header for uploaded audio files"""
    duration_formatted = audio_metadata.get('duration_formatted', 'Unknown')
    file_size = audio_metadata.get('file_size_mb', 'Unknown')
    
    header = f"""Audio File Information:
Original Filename: {audio_metadata.get('original_filename', 'Unknown')}
File Size: {file_size} MB
Duration: {duration_formatted}
Audio Format: {audio_metadata.get('audio_format', 'Unknown').upper()}
Channels: {audio_metadata.get('channels', 'Unknown')}
Sample Rate: {audio_metadata.get('sample_rate', 'Unknown')} Hz
Processed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

============================================================

"""
    return header


def _create_final_archive(project_dir, project_name, progress_callback):
    """Create final ZIP archive"""
    if progress_callback:
        progress_callback(30, "Creating ZIP archive...")
    
    zip_filename = f"{project_name}.zip"
    downloads_dir = os.path.dirname(project_dir)
    zip_path = os.path.join(downloads_dir, zip_filename)
    
    result = create_zip_archive(project_dir, zip_path)
    
    if progress_callback:
        progress_callback(100, "ZIP archive created successfully!")
    
    return result


def _format_duration(seconds):
    """Format duration in seconds to readable format"""
    if not seconds or seconds < 0:
        return "Unknown"
    
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    
    if hours > 0:
        return f"{hours}h {minutes}m {secs}s"
    elif minutes > 0:
        return f"{minutes}m {secs}s"
    else:
        return f"{secs}s"


# Main function for testing
def main():
    """Main function for testing purposes"""
    test_audio_path = "/path/to/test/audio.mp3"
    transcription, translation, audio_title, error = process_uploaded_audio_simple(test_audio_path)
    if error:
        print("Error:", error)
    else:
        print("Audio Title:", audio_title)
        print("Transcription:\n", transcription)
        if translation:
            print("\nTraditional Chinese Translation:\n", translation)


if __name__ == "__main__":
    main()
