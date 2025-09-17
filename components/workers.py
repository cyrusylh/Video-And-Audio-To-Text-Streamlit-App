"""
Background Worker Functions Component
Handles background processing for YouTube videos and audio files
"""

import os
import shutil
import tempfile
import threading
from use_cases.youtube_to_text_module import process_youtube_video_organized
from use_cases.audio_upload_processor import process_uploaded_audio_organized


def process_video_worker(video_url, result_queue, max_duration=None, include_translation=True):
    """Worker function to process video in a separate thread with organized output"""
    def progress_callback(progress, text):
        result_queue.put({
            'type': 'progress',
            'progress': progress,
            'text': text
        })
    
    try:
        english_file, chinese_file, zip_file, project_dir, error = process_youtube_video_organized(video_url, progress_callback)
        
        if error:
            result_queue.put({
                'type': 'result',
                'status': 'error',
                'error': error
            })
        else:
            result_queue.put({
                'type': 'result',
                'status': 'success',
                'english_file': english_file,
                'chinese_file': chinese_file,
                'zip_file': zip_file,
                'project_folder': project_dir,
                'processing_time': 0,  # Will be calculated by the processor
                'stats': {
                    'chunks_processed': 0,
                    'total_duration': 0,
                    'words_transcribed': 0,
                    'translation_included': include_translation
                }
            })
    except Exception as e:
        result_queue.put({
            'type': 'result',
            'status': 'error',
            'error': str(e)
        })


def process_audio_worker(audio_file_path, original_filename, result_queue, include_translation=True):
    """Worker function to process uploaded audio in a separate thread with organized output"""
    
    # Validate inputs
    if not hasattr(result_queue, 'put'):
        print(f"ERROR: Invalid result_queue type: {type(result_queue)}")
        print(f"Arguments received: audio_file_path={type(audio_file_path)}, original_filename={type(original_filename)}, result_queue={type(result_queue)}, include_translation={type(include_translation)}")
        return
    
    def progress_callback(progress, text):
        try:
            result_queue.put({
                'type': 'progress',
                'progress': progress,
                'text': text
            })
            # Also print for debugging
            print(f"Worker progress: {progress}% - {text}")
        except Exception as e:
            print(f"Error in progress_callback: {e}")
    
    try:
        # Send initial progress immediately
        progress_callback(1, "Starting audio processing...")
        
        english_file, chinese_file, zip_file, project_dir, error = process_uploaded_audio_organized(
            audio_file_path, original_filename, progress_callback
        )
        
        if error:
            result_queue.put({
                'type': 'result',
                'status': 'error',
                'error': error
            })
        else:
            result_queue.put({
                'type': 'result',
                'status': 'success',
                'english_file': english_file,
                'chinese_file': chinese_file,
                'zip_file': zip_file,
                'project_folder': project_dir,
                'processing_time': 0,  # Will be calculated by the processor
                'stats': {
                    'chunks_processed': 0,
                    'total_duration': 0,
                    'words_transcribed': 0,
                    'translation_included': include_translation
                }
            })
    except Exception as e:
        try:
            result_queue.put({
                'type': 'result',
                'status': 'error',
                'error': str(e)
            })
        except Exception as queue_error:
            print(f"Error putting result in queue: {queue_error}")
            print(f"Original error: {e}")
            print(f"Result queue type: {type(result_queue)}")
    finally:
        # Clean up the temporary audio file
        try:
            if os.path.exists(audio_file_path):
                os.remove(audio_file_path)
            # Clean up temp directory
            temp_dir = os.path.dirname(audio_file_path)
            if os.path.exists(temp_dir) and temp_dir != '/':
                shutil.rmtree(temp_dir)
        except:
            pass


def process_video_file_worker(video_file_path, original_filename, result_queue, include_translation=True):
    """Worker function to process uploaded video file by converting to audio first"""
    
    # Validate inputs
    if not hasattr(result_queue, 'put'):
        print(f"ERROR: Invalid result_queue type: {type(result_queue)}")
        return
    
    def progress_callback(progress, text):
        try:
            result_queue.put({
                'type': 'progress',
                'progress': progress,
                'text': text
            })
            # Also print for debugging
            print(f"Video worker progress: {progress}% - {text}")
        except Exception as e:
            print(f"Error in progress_callback: {e}")
    
    try:
        # Send initial progress immediately
        progress_callback(1, "Starting video processing...")
        
        # Step 1: Convert video to audio
        progress_callback(10, "🎬 Converting video to audio...")
        
        import subprocess
        audio_file_path = video_file_path.rsplit('.', 1)[0] + '.wav'
        
        # Use ffmpeg to extract audio from video
        try:
            progress_callback(12, "🔧 Extracting audio track from video...")
            # Add timeout to prevent hanging
            result = subprocess.run([
                'ffmpeg', '-i', video_file_path, '-vn', '-acodec', 'pcm_s16le', 
                '-ar', '44100', '-ac', '2', audio_file_path, '-y'
            ], check=True, capture_output=True, timeout=120)  # 2 minute timeout
            progress_callback(18, "✅ Audio extraction completed")
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
            # Try alternative approach with pydub if ffmpeg fails
            try:
                progress_callback(14, "🔄 Trying fallback conversion method...")
                from pydub import AudioSegment
                progress_callback(15, "📽️ Loading video file...")
                video = AudioSegment.from_file(video_file_path)
                progress_callback(16, "🎵 Converting to audio format...")
                video.export(audio_file_path, format="wav")
                progress_callback(18, "✅ Audio conversion completed (fallback)")
            except Exception as pydub_error:
                # If both methods fail, provide detailed error message
                ffmpeg_error = f"FFmpeg error: {str(e)}"
                pydub_error_msg = f"Pydub error: {str(pydub_error)}"
                raise Exception(f"Failed to convert video to audio. {ffmpeg_error}. {pydub_error_msg}. Please ensure your video file is valid and not corrupted.")
        
        progress_callback(20, "✅ Video converted to audio, starting transcription...")
        
        # Step 2: Create a wrapped progress callback for audio processing
        # Map audio processing progress (0-100%) to video processing progress (20-100%)
        def wrapped_progress_callback(audio_progress, audio_text):
            # Ensure audio_progress is in the right scale (0-100)
            if audio_progress <= 1.0:
                audio_progress = audio_progress * 100
            
            # Map 0-100 to 20-100
            video_progress = 20 + (audio_progress * 0.8)
            progress_callback(video_progress, audio_text)
        
        # Step 3: Process the audio file using existing audio processing
        audio_filename = original_filename.rsplit('.', 1)[0] + '.wav'
        english_file, chinese_file, zip_file, project_dir, error = process_uploaded_audio_organized(
            audio_file_path, audio_filename, wrapped_progress_callback
        )
        
        # Clean up the temporary audio file
        try:
            if os.path.exists(audio_file_path):
                os.remove(audio_file_path)
        except:
            pass
        
        if error:
            result_queue.put({
                'type': 'result',
                'status': 'error',
                'error': error
            })
        else:
            result_queue.put({
                'type': 'result',
                'status': 'success',
                'english_file': english_file,
                'chinese_file': chinese_file,
                'zip_file': zip_file,
                'project_folder': project_dir,
                'processing_time': 0,
                'stats': {
                    'chunks_processed': 0,
                    'total_duration': 0,
                    'words_transcribed': 0,
                    'translation_included': include_translation
                }
            })
    except Exception as e:
        try:
            result_queue.put({
                'type': 'result',
                'status': 'error',
                'error': str(e)
            })
        except Exception as queue_error:
            print(f"Error putting result in queue: {queue_error}")
            print(f"Original error: {e}")
    finally:
        # Clean up the video and audio files
        try:
            if os.path.exists(video_file_path):
                os.remove(video_file_path)
            # Clean up temp directory
            temp_dir = os.path.dirname(video_file_path)
            if os.path.exists(temp_dir) and temp_dir != '/':
                shutil.rmtree(temp_dir)
        except:
            pass


def start_youtube_processing(video_url, result_queue, include_translation=True):
    """Start YouTube video processing in background thread"""
    worker = threading.Thread(
        target=process_video_worker,
        args=(video_url, result_queue, None, include_translation)
    )
    worker.daemon = True
    worker.start()
    return worker


def start_audio_processing(audio_file_path, original_filename, result_queue, include_translation=True):
    """Start audio file processing in background thread"""
    worker = threading.Thread(
        target=process_audio_worker,
        args=(audio_file_path, original_filename, result_queue, include_translation)
    )
    worker.daemon = True
    worker.start()
    return worker


def start_video_file_processing(video_file_path, original_filename, result_queue, include_translation=True):
    """Start video file processing in background thread"""
    worker = threading.Thread(
        target=process_video_file_worker,
        args=(video_file_path, original_filename, result_queue, include_translation)
    )
    worker.daemon = True
    worker.start()
    return worker


def start_video_processing(video_file_path, original_filename, result_queue, include_translation=True):
    """Start video file processing in background thread"""
    worker = threading.Thread(
        target=process_video_file_worker,
        args=(video_file_path, original_filename, result_queue, include_translation)
    )
    worker.daemon = True
    worker.start()
    return worker
