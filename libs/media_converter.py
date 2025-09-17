"""
Media Conversion Module
Handles audio format conversion and chunking for speech recognition
"""

from pydub import AudioSegment
import os
import tempfile
from datetime import datetime


def convert_audio_to_wav(audio_file, output_dir=None, chunk_duration=300):
    """
    Convert audio to WAV format and split into chunks for processing
    chunk_duration: duration of each chunk in seconds (default 300s = 5 minutes)
    Returns: list of wav file paths for each chunk
    """
    if output_dir is None:
        output_dir = tempfile.gettempdir()
    
    try:
        audio = AudioSegment.from_file(audio_file)
        
        # Calculate total duration
        total_duration = len(audio) / 1000  # Convert to seconds
        print(f"Audio duration: {total_duration:.1f}s")
        
        # If audio is shorter than chunk duration, return single file
        if total_duration <= chunk_duration:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            wav_file = os.path.join(output_dir, f'audio_{timestamp}.wav')
            
            # Export with optimized settings for speech recognition
            audio.export(
                wav_file, 
                format='wav',
                parameters=["-ac", "1", "-ar", "16000"]  # Mono, 16kHz sample rate
            )
            return [wav_file]
        
        # Split audio into chunks
        chunk_length_ms = chunk_duration * 1000  # Convert to milliseconds
        chunks = []
        wav_files = []
        
        for i in range(0, len(audio), chunk_length_ms):
            chunk = audio[i:i + chunk_length_ms]
            chunks.append(chunk)
        
        print(f"Split into {len(chunks)} chunks of {chunk_duration}s each")
        
        # Export each chunk as a separate WAV file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        for i, chunk in enumerate(chunks):
            wav_file = os.path.join(output_dir, f'audio_chunk_{i}_{timestamp}.wav')
            
            # Export with optimized settings for speech recognition
            chunk.export(
                wav_file, 
                format='wav',
                parameters=["-ac", "1", "-ar", "16000"]  # Mono, 16kHz sample rate
            )
            wav_files.append(wav_file)
        
        return wav_files
        
    except Exception as e:
        raise Exception(f"Audio conversion failed: {str(e)}")


def optimize_audio_for_speech(audio_segment):
    """
    Optimize audio segment for better speech recognition
    """
    # Normalize audio
    normalized = audio_segment.normalize()
    
    # Convert to mono
    mono = normalized.set_channels(1)
    
    # Set optimal sample rate for speech recognition
    optimized = mono.set_frame_rate(16000)
    
    return optimized


def get_audio_info(audio_file):
    """
    Get basic information about an audio file
    """
    try:
        audio = AudioSegment.from_file(audio_file)
        return {
            'duration_seconds': len(audio) / 1000,
            'channels': audio.channels,
            'frame_rate': audio.frame_rate,
            'sample_width': audio.sample_width,
            'format': audio_file.split('.')[-1].lower()
        }
    except Exception as e:
        return {'error': str(e)}
