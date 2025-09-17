"""
YouTube Download Module
Handles YouTube video/audio downloading with multiple fallback methods
"""

from pytube import YouTube
import os
import tempfile
from datetime import datetime
import yt_dlp


def download_youtube_audio_ytdlp(video_url, output_dir=None):
    """
    Download YouTube audio using yt-dlp as fallback
    """
    if output_dir is None:
        output_dir = tempfile.gettempdir()
    
    # Create a unique filename
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_template = os.path.join(output_dir, f'audio_{timestamp}.%(ext)s')
    
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': output_template,
        'extractaudio': True,
        'audioformat': 'mp4',
        'quiet': True,
        'no_warnings': True,
    }
    
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        # Get video info first
        info = ydl.extract_info(video_url, download=False)
        video_title = info.get('title', 'Unknown Video')
        
        # Download the audio
        ydl.download([video_url])
        
        # Find the downloaded file
        for ext in ['mp4', 'm4a', 'webm', 'opus']:
            potential_file = os.path.join(output_dir, f'audio_{timestamp}.{ext}')
            if os.path.exists(potential_file):
                return potential_file, video_title
    
    raise Exception("Failed to download audio file")


def download_youtube_audio(video_url, output_dir=None):
    """
    Download YouTube video audio with pytube as primary method and yt-dlp as fallback
    """
    if output_dir is None:
        output_dir = tempfile.gettempdir()
    
    # Try pytube first
    try:
        # Try different approaches for YouTube object creation
        yt = YouTube(video_url, use_oauth=False, allow_oauth_cache=False)
        
        # Get video title first
        video_title = yt.title or "Unknown Video"
        
        # Try to get audio stream with different approaches
        audio_stream = None
        
        # Method 1: Try adaptive audio stream
        audio_streams = yt.streams.filter(only_audio=True, adaptive=True)
        if audio_streams:
            audio_stream = audio_streams.first()
        
        # Method 2: Try progressive streams if adaptive fails
        if not audio_stream:
            audio_streams = yt.streams.filter(only_audio=True)
            if audio_streams:
                audio_stream = audio_streams.first()
        
        # Method 3: Try any stream with audio
        if not audio_stream:
            audio_streams = yt.streams.filter(progressive=True, file_extension='mp4')
            if audio_streams:
                audio_stream = audio_streams.first()
        
        if not audio_stream:
            raise Exception("No suitable audio stream found")
        
        # Create a unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f'audio_{timestamp}.mp4'
        
        audio_file = audio_stream.download(output_path=output_dir, filename=filename)
        return audio_file, video_title
        
    except Exception as pytube_error:
        # Fallback to yt-dlp
        try:
            return download_youtube_audio_ytdlp(video_url, output_dir)
        except Exception as ytdlp_error:
            raise Exception(f"Both pytube ({str(pytube_error)}) and yt-dlp ({str(ytdlp_error)}) failed")


def get_video_info(video_url):
    """
    Get basic video information from YouTube URL
    """
    try:
        # Try with pytube first
        yt = YouTube(video_url)
        return {
            'title': yt.title,
            'id': yt.video_id,
            'duration': str(yt.length) + ' seconds' if yt.length else 'Unknown'
        }
    except:
        try:
            # Fallback to yt-dlp
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=False)
                return {
                    'title': info.get('title', 'Unknown_Video'),
                    'id': info.get('id', 'unknown_id'),
                    'duration': str(info.get('duration', 'Unknown')) + ' seconds' if info.get('duration') else 'Unknown'
                }
        except:
            return {
                'title': 'Unknown_Video',
                'id': 'unknown_id',
                'duration': 'Unknown'
            }
