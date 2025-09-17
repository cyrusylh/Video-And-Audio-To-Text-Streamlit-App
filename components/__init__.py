"""
Components Package Initialization
Exports all UI components for easy importing
"""

from .session_manager import (
    initialize_session_state,
    reset_processing_state,
    reset_all_state,
    reset_session,
    set_processing,
    update_progress,
    get_progress,
    add_processed_file,
    get_processed_files,
    is_processing,
    get_cache_info,
    clear_cache
)

from .workers import (
    start_youtube_processing,
    start_audio_processing,
    start_video_processing
)

from .sidebar import (
    render_sidebar
)

from .youtube_input import (
    render_youtube_section,
    handle_youtube_processing
)

from .audio_upload import (
    render_audio_upload_section,
    render_audio_file_info,
    handle_audio_processing,
    get_supported_formats
)

from .progress import (
    render_progress_section,
    render_processing_controls,
    update_progress_from_worker,
    add_progress_history
)

from .video_upload import (
    render_video_upload_section,
    render_video_file_info,
    handle_video_processing,
    get_supported_video_formats
)

from .results import (
    render_results_section,
    render_error_section
)

from .cache_manager import (
    render_cache_section,
    get_cached_files,
    get_cache_statistics,
    clear_all_cache
)

__all__ = [
    # Session management
    'initialize_session_state',
    'reset_session',
    'set_processing',
    'update_progress',
    'get_cache_info',
    'clear_cache',
    
    # Background workers
    'start_youtube_processing',
    'start_audio_processing',
    'start_video_processing',
    
    # UI components
    'render_sidebar',
    'render_youtube_section',
    'handle_youtube_processing',
    'render_audio_upload_section',
    'render_audio_file_info',
    'handle_audio_processing',
    'get_supported_formats',
    'render_video_upload_section',
    'render_video_file_info',
    'handle_video_processing',
    'get_supported_video_formats',
    'render_progress_section',
    'render_processing_controls',
    'update_progress_from_worker',
    'add_progress_history',
    'render_results_section',
    'render_error_section',
    'render_cache_section',
    'get_cached_files',
    'get_cache_statistics',
    'clear_all_cache'
]
