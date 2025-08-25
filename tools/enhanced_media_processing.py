"""
Enhanced Media Processing Tools
Provides comprehensive image, video, and audio processing capabilities.
"""

import os
import time
import logging
import subprocess
import tempfile
import json
from pathlib import Path
from typing import Dict, List, Any, Optional, Union, Tuple
import mimetypes

try:
    from PIL import Image, ImageEnhance, ImageFilter, ImageOps, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logging.warning("PIL not available. Image processing will be limited.")

try:
    import cv2
    import numpy as np
    OPENCV_AVAILABLE = True
except ImportError:
    OPENCV_AVAILABLE = False
    logging.warning("OpenCV not available. Advanced image processing will be limited.")

try:
    from moviepy.editor import VideoFileClip, AudioFileClip, CompositeVideoClip, concatenate_videoclips
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False
    logging.warning("MoviePy not available. Video processing will be limited.")

try:
    import librosa
    import soundfile as sf
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    logging.warning("Audio libraries not available. Audio processing will be limited.")

try:
    import yt_dlp
    YTDLP_AVAILABLE = True
except ImportError:
    YTDLP_AVAILABLE = False
    logging.warning("yt-dlp not available. YouTube download will be limited.")

from enhanced_agent_core import ToolMetadata, ToolResult, ToolCategory

logger = logging.getLogger(__name__)

class EnhancedMediaProcessing:
    """Enhanced media processing with comprehensive format support and intelligent features."""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="media_processing_")
        self.supported_image_formats = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp']
        self.supported_video_formats = ['.mp4', '.avi', '.mov', '.mkv', '.wmv', '.flv', '.webm']
        self.supported_audio_formats = ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a']
        
    def resize_image(self, input_path: str, output_path: str, width: int = None, height: int = None, 
                    maintain_aspect: bool = True, quality: int = 95) -> ToolResult:
        """Enhanced image resizing with aspect ratio preservation."""
        try:
            if not PIL_AVAILABLE:
                return ToolResult(success=False, error="PIL not available for image processing")
            
            start_time = time.time()
            input_path_obj = Path(input_path)
            output_path_obj = Path(output_path)
            
            if not input_path_obj.exists():
                return ToolResult(
                    success=False,
                    error=f"Input image does not exist: {input_path}",
                    metadata={"input_path": str(input_path_obj)}
                )
            
            # Create output directory if needed
            output_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            # Open and process image
            with Image.open(input_path) as img:
                original_size = img.size
                original_format = img.format
                
                # Calculate new size
                if width and height:
                    if maintain_aspect:
                        # Calculate aspect ratio preserving size
                        aspect_ratio = original_size[0] / original_size[1]
                        if width / height > aspect_ratio:
                            width = int(height * aspect_ratio)
                        else:
                            height = int(width / aspect_ratio)
                    new_size = (width, height)
                elif width:
                    aspect_ratio = original_size[1] / original_size[0]
                    new_size = (width, int(width * aspect_ratio))
                elif height:
                    aspect_ratio = original_size[0] / original_size[1]
                    new_size = (int(height * aspect_ratio), height)
                else:
                    return ToolResult(success=False, error="Either width or height must be specified")
                
                # Resize image with high quality resampling
                resized_img = img.resize(new_size, Image.Resampling.LANCZOS)
                
                # Save with specified quality
                save_kwargs = {}
                if output_path_obj.suffix.lower() in ['.jpg', '.jpeg']:
                    save_kwargs['quality'] = quality
                    save_kwargs['optimize'] = True
                elif output_path_obj.suffix.lower() == '.png':
                    save_kwargs['optimize'] = True
                
                resized_img.save(output_path, **save_kwargs)
            
            # Get output file info
            output_size = output_path_obj.stat().st_size
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "input_path": str(input_path_obj.absolute()),
                    "output_path": str(output_path_obj.absolute()),
                    "original_size": original_size,
                    "new_size": new_size,
                    "original_format": original_format,
                    "output_format": output_path_obj.suffix.upper()[1:],
                    "file_size": output_size,
                    "quality": quality,
                    "aspect_maintained": maintain_aspect
                },
                execution_time=execution_time,
                metadata={"operation": "resize_image", "size_reduction": True}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to resize image: {str(e)}",
                metadata={"input_path": input_path, "output_path": output_path, "error_type": type(e).__name__}
            )
    
    def convert_image_format(self, input_path: str, output_path: str, quality: int = 95, 
                           optimize: bool = True) -> ToolResult:
        """Convert image between different formats."""
        try:
            if not PIL_AVAILABLE:
                return ToolResult(success=False, error="PIL not available for image processing")
            
            start_time = time.time()
            input_path_obj = Path(input_path)
            output_path_obj = Path(output_path)
            
            if not input_path_obj.exists():
                return ToolResult(
                    success=False,
                    error=f"Input image does not exist: {input_path}",
                    metadata={"input_path": str(input_path_obj)}
                )
            
            # Create output directory if needed
            output_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            # Open and convert image
            with Image.open(input_path) as img:
                original_format = img.format
                original_size = input_path_obj.stat().st_size
                
                # Handle transparency for formats that don't support it
                output_format = output_path_obj.suffix.lower()
                if output_format in ['.jpg', '.jpeg'] and img.mode in ['RGBA', 'LA']:
                    # Create white background for JPEG
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                    img = background
                
                # Save with format-specific options
                save_kwargs = {}
                if output_format in ['.jpg', '.jpeg']:
                    save_kwargs['quality'] = quality
                    save_kwargs['optimize'] = optimize
                elif output_format == '.png':
                    save_kwargs['optimize'] = optimize
                elif output_format == '.webp':
                    save_kwargs['quality'] = quality
                    save_kwargs['method'] = 6  # Best compression
                
                img.save(output_path, **save_kwargs)
            
            # Get output file info
            output_size = output_path_obj.stat().st_size
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "input_path": str(input_path_obj.absolute()),
                    "output_path": str(output_path_obj.absolute()),
                    "original_format": original_format,
                    "output_format": output_path_obj.suffix.upper()[1:],
                    "original_size": original_size,
                    "output_size": output_size,
                    "size_change": output_size - original_size,
                    "compression_ratio": (original_size - output_size) / original_size if original_size > 0 else 0,
                    "quality": quality,
                    "optimized": optimize
                },
                execution_time=execution_time,
                metadata={"operation": "convert_image_format", "format_changed": True}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to convert image format: {str(e)}",
                metadata={"input_path": input_path, "output_path": output_path, "error_type": type(e).__name__}
            )
    
    def enhance_image(self, input_path: str, output_path: str, brightness: float = 1.0, 
                     contrast: float = 1.0, saturation: float = 1.0, sharpness: float = 1.0) -> ToolResult:
        """Enhance image with brightness, contrast, saturation, and sharpness adjustments."""
        try:
            if not PIL_AVAILABLE:
                return ToolResult(success=False, error="PIL not available for image processing")
            
            start_time = time.time()
            input_path_obj = Path(input_path)
            output_path_obj = Path(output_path)
            
            if not input_path_obj.exists():
                return ToolResult(
                    success=False,
                    error=f"Input image does not exist: {input_path}",
                    metadata={"input_path": str(input_path_obj)}
                )
            
            # Create output directory if needed
            output_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            # Open and enhance image
            with Image.open(input_path) as img:
                enhanced_img = img.copy()
                
                # Apply enhancements
                if brightness != 1.0:
                    enhancer = ImageEnhance.Brightness(enhanced_img)
                    enhanced_img = enhancer.enhance(brightness)
                
                if contrast != 1.0:
                    enhancer = ImageEnhance.Contrast(enhanced_img)
                    enhanced_img = enhancer.enhance(contrast)
                
                if saturation != 1.0:
                    enhancer = ImageEnhance.Color(enhanced_img)
                    enhanced_img = enhancer.enhance(saturation)
                
                if sharpness != 1.0:
                    enhancer = ImageEnhance.Sharpness(enhanced_img)
                    enhanced_img = enhancer.enhance(sharpness)
                
                # Save enhanced image
                enhanced_img.save(output_path, quality=95, optimize=True)
            
            # Get output file info
            output_size = output_path_obj.stat().st_size
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "input_path": str(input_path_obj.absolute()),
                    "output_path": str(output_path_obj.absolute()),
                    "enhancements": {
                        "brightness": brightness,
                        "contrast": contrast,
                        "saturation": saturation,
                        "sharpness": sharpness
                    },
                    "file_size": output_size,
                    "enhanced": any(val != 1.0 for val in [brightness, contrast, saturation, sharpness])
                },
                execution_time=execution_time,
                metadata={"operation": "enhance_image", "enhancements_applied": True}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to enhance image: {str(e)}",
                metadata={"input_path": input_path, "output_path": output_path, "error_type": type(e).__name__}
            )
    
    def apply_image_filter(self, input_path: str, output_path: str, filter_type: str = "blur", 
                          intensity: float = 1.0) -> ToolResult:
        """Apply various filters to images."""
        try:
            if not PIL_AVAILABLE:
                return ToolResult(success=False, error="PIL not available for image processing")
            
            start_time = time.time()
            input_path_obj = Path(input_path)
            output_path_obj = Path(output_path)
            
            if not input_path_obj.exists():
                return ToolResult(
                    success=False,
                    error=f"Input image does not exist: {input_path}",
                    metadata={"input_path": str(input_path_obj)}
                )
            
            # Create output directory if needed
            output_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            # Open and apply filter
            with Image.open(input_path) as img:
                filtered_img = img.copy()
                
                # Apply different filters based on type
                if filter_type.lower() == "blur":
                    filtered_img = filtered_img.filter(ImageFilter.GaussianBlur(radius=intensity))
                elif filter_type.lower() == "sharpen":
                    filtered_img = filtered_img.filter(ImageFilter.UnsharpMask(radius=intensity))
                elif filter_type.lower() == "edge":
                    filtered_img = filtered_img.filter(ImageFilter.FIND_EDGES)
                elif filter_type.lower() == "emboss":
                    filtered_img = filtered_img.filter(ImageFilter.EMBOSS)
                elif filter_type.lower() == "smooth":
                    filtered_img = filtered_img.filter(ImageFilter.SMOOTH_MORE)
                elif filter_type.lower() == "detail":
                    filtered_img = filtered_img.filter(ImageFilter.DETAIL)
                elif filter_type.lower() == "grayscale":
                    filtered_img = ImageOps.grayscale(filtered_img)
                elif filter_type.lower() == "invert":
                    filtered_img = ImageOps.invert(filtered_img)
                elif filter_type.lower() == "posterize":
                    filtered_img = ImageOps.posterize(filtered_img, int(intensity))
                else:
                    return ToolResult(
                        success=False,
                        error=f"Unsupported filter type: {filter_type}",
                        metadata={"supported_filters": ["blur", "sharpen", "edge", "emboss", "smooth", "detail", "grayscale", "invert", "posterize"]}
                    )
                
                # Save filtered image
                filtered_img.save(output_path, quality=95, optimize=True)
            
            # Get output file info
            output_size = output_path_obj.stat().st_size
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data={
                    "input_path": str(input_path_obj.absolute()),
                    "output_path": str(output_path_obj.absolute()),
                    "filter_type": filter_type,
                    "intensity": intensity,
                    "file_size": output_size
                },
                execution_time=execution_time,
                metadata={"operation": "apply_image_filter", "filter_applied": filter_type}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to apply image filter: {str(e)}",
                metadata={"input_path": input_path, "output_path": output_path, "filter_type": filter_type, "error_type": type(e).__name__}
            )
    
    def download_youtube_video(self, url: str, output_path: str, quality: str = "best", 
                              audio_only: bool = False, format_preference: str = "mp4") -> ToolResult:
        """Download YouTube video with quality options."""
        try:
            if not YTDLP_AVAILABLE:
                # Fallback to using youtube-dl command if available
                return self._download_youtube_fallback(url, output_path, quality, audio_only, format_preference)
            
            start_time = time.time()
            output_path_obj = Path(output_path)
            
            # Create output directory if needed
            output_path_obj.parent.mkdir(parents=True, exist_ok=True)
            
            # Configure yt-dlp options
            ydl_opts = {
                'outtmpl': str(output_path_obj / '%(title)s.%(ext)s'),
                'format': self._get_youtube_format(quality, audio_only, format_preference),
                'writeinfojson': True,
                'writesubtitles': False,
                'writeautomaticsub': False,
            }
            
            if audio_only:
                ydl_opts['format'] = 'bestaudio/best'
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }]
            
            # Download video
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                video_title = info.get('title', 'Unknown')
                duration = info.get('duration', 0)
                uploader = info.get('uploader', 'Unknown')
                
                ydl.download([url])
            
            # Find downloaded files
            downloaded_files = list(output_path_obj.glob('*'))
            video_file = None
            info_file = None
            
            for file in downloaded_files:
                if file.suffix.lower() in self.supported_video_formats + self.supported_audio_formats:
                    video_file = file
                elif file.suffix == '.info.json':
                    info_file = file
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=video_file is not None,
                data={
                    "url": url,
                    "output_path": str(output_path_obj.absolute()),
                    "video_file": str(video_file) if video_file else None,
                    "info_file": str(info_file) if info_file else None,
                    "title": video_title,
                    "duration": duration,
                    "uploader": uploader,
                    "quality": quality,
                    "audio_only": audio_only,
                    "format_preference": format_preference,
                    "file_size": video_file.stat().st_size if video_file else 0
                },
                execution_time=execution_time,
                metadata={"operation": "download_youtube_video", "download_successful": video_file is not None}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to download YouTube video: {str(e)}",
                metadata={"url": url, "output_path": output_path, "error_type": type(e).__name__}
            )
    
    def _download_youtube_fallback(self, url: str, output_path: str, quality: str, 
                                  audio_only: bool, format_preference: str) -> ToolResult:
        """Fallback YouTube download using command line tools."""
        try:
            start_time = time.time()
            output_path_obj = Path(output_path)
            output_path_obj.mkdir(parents=True, exist_ok=True)
            
            # Try yt-dlp command
            cmd = ['yt-dlp', '--output', str(output_path_obj / '%(title)s.%(ext)s')]
            
            if audio_only:
                cmd.extend(['--extract-audio', '--audio-format', 'mp3'])
            else:
                cmd.extend(['--format', f'best[ext={format_preference}]/best'])
            
            cmd.append(url)
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            if result.returncode == 0:
                # Find downloaded files
                downloaded_files = list(output_path_obj.glob('*'))
                video_file = None
                
                for file in downloaded_files:
                    if file.suffix.lower() in self.supported_video_formats + self.supported_audio_formats:
                        video_file = file
                        break
                
                execution_time = time.time() - start_time
                
                return ToolResult(
                    success=video_file is not None,
                    data={
                        "url": url,
                        "output_path": str(output_path_obj.absolute()),
                        "video_file": str(video_file) if video_file else None,
                        "quality": quality,
                        "audio_only": audio_only,
                        "method": "command_line",
                        "file_size": video_file.stat().st_size if video_file else 0
                    },
                    execution_time=execution_time,
                    metadata={"operation": "download_youtube_fallback", "method": "yt-dlp_command"}
                )
            else:
                return ToolResult(
                    success=False,
                    error=f"Command failed: {result.stderr}",
                    metadata={"command": " ".join(cmd), "return_code": result.returncode}
                )
                
        except subprocess.TimeoutExpired:
            return ToolResult(
                success=False,
                error="Download timeout (5 minutes exceeded)",
                metadata={"timeout": 300}
            )
        except FileNotFoundError:
            return ToolResult(
                success=False,
                error="yt-dlp not found. Please install yt-dlp for YouTube download functionality.",
                metadata={"missing_dependency": "yt-dlp"}
            )
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Fallback download failed: {str(e)}",
                metadata={"error_type": type(e).__name__}
            )
    
    def _get_youtube_format(self, quality: str, audio_only: bool, format_preference: str) -> str:
        """Get yt-dlp format string based on preferences."""
        if audio_only:
            return 'bestaudio/best'
        
        quality_map = {
            'best': f'best[ext={format_preference}]/best',
            'worst': f'worst[ext={format_preference}]/worst',
            '720p': f'best[height<=720][ext={format_preference}]/best[height<=720]',
            '480p': f'best[height<=480][ext={format_preference}]/best[height<=480]',
            '360p': f'best[height<=360][ext={format_preference}]/best[height<=360]'
        }
        
        return quality_map.get(quality, f'best[ext={format_preference}]/best')
    
    def get_media_info(self, file_path: str) -> ToolResult:
        """Get comprehensive media file information."""
        try:
            start_time = time.time()
            file_path_obj = Path(file_path)
            
            if not file_path_obj.exists():
                return ToolResult(
                    success=False,
                    error=f"Media file does not exist: {file_path}",
                    metadata={"path": str(file_path_obj)}
                )
            
            file_extension = file_path_obj.suffix.lower()
            file_size = file_path_obj.stat().st_size
            mime_type = mimetypes.guess_type(str(file_path_obj))[0]
            
            media_info = {
                "file_path": str(file_path_obj.absolute()),
                "file_name": file_path_obj.name,
                "file_size": file_size,
                "extension": file_extension,
                "mime_type": mime_type
            }
            
            # Get format-specific information
            if file_extension in self.supported_image_formats and PIL_AVAILABLE:
                with Image.open(file_path) as img:
                    media_info.update({
                        "media_type": "image",
                        "dimensions": img.size,
                        "width": img.size[0],
                        "height": img.size[1],
                        "format": img.format,
                        "mode": img.mode,
                        "has_transparency": img.mode in ['RGBA', 'LA'] or 'transparency' in img.info
                    })
            
            elif file_extension in self.supported_video_formats:
                media_info["media_type"] = "video"
                
                # Try to get video info using ffprobe if available
                try:
                    cmd = ['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams', str(file_path_obj)]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    
                    if result.returncode == 0:
                        ffprobe_data = json.loads(result.stdout)
                        format_info = ffprobe_data.get('format', {})
                        video_stream = next((s for s in ffprobe_data.get('streams', []) if s.get('codec_type') == 'video'), {})
                        audio_stream = next((s for s in ffprobe_data.get('streams', []) if s.get('codec_type') == 'audio'), {})
                        
                        media_info.update({
                            "duration": float(format_info.get('duration', 0)),
                            "bitrate": int(format_info.get('bit_rate', 0)),
                            "video_codec": video_stream.get('codec_name'),
                            "width": int(video_stream.get('width', 0)),
                            "height": int(video_stream.get('height', 0)),
                            "fps": eval(video_stream.get('r_frame_rate', '0/1')),
                            "audio_codec": audio_stream.get('codec_name'),
                            "audio_channels": int(audio_stream.get('channels', 0)),
                            "sample_rate": int(audio_stream.get('sample_rate', 0))
                        })
                except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
                    # Fallback to basic info
                    media_info["ffprobe_available"] = False
            
            elif file_extension in self.supported_audio_formats:
                media_info["media_type"] = "audio"
                
                # Try to get audio info using ffprobe
                try:
                    cmd = ['ffprobe', '-v', 'quiet', '-print_format', 'json', '-show_format', '-show_streams', str(file_path_obj)]
                    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
                    
                    if result.returncode == 0:
                        ffprobe_data = json.loads(result.stdout)
                        format_info = ffprobe_data.get('format', {})
                        audio_stream = next((s for s in ffprobe_data.get('streams', []) if s.get('codec_type') == 'audio'), {})
                        
                        media_info.update({
                            "duration": float(format_info.get('duration', 0)),
                            "bitrate": int(format_info.get('bit_rate', 0)),
                            "audio_codec": audio_stream.get('codec_name'),
                            "channels": int(audio_stream.get('channels', 0)),
                            "sample_rate": int(audio_stream.get('sample_rate', 0))
                        })
                except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
                    media_info["ffprobe_available"] = False
            
            else:
                media_info["media_type"] = "unknown"
            
            execution_time = time.time() - start_time
            
            return ToolResult(
                success=True,
                data=media_info,
                execution_time=execution_time,
                metadata={"operation": "get_media_info", "media_type": media_info.get("media_type", "unknown")}
            )
            
        except Exception as e:
            return ToolResult(
                success=False,
                error=f"Failed to get media info: {str(e)}",
                metadata={"file_path": file_path, "error_type": type(e).__name__}
            )

# Global media processing instance
media_processing = EnhancedMediaProcessing()

# Tool function wrappers for the registry
def resize_image(input_path: str, output_path: str, width: int = None, height: int = None, 
                maintain_aspect: bool = True, quality: int = 95, context: Dict[str, Any] = None) -> ToolResult:
    """Resize image with aspect ratio preservation."""
    return media_processing.resize_image(input_path, output_path, width, height, maintain_aspect, quality)

def convert_image_format(input_path: str, output_path: str, quality: int = 95, 
                        optimize: bool = True, context: Dict[str, Any] = None) -> ToolResult:
    """Convert image between different formats."""
    return media_processing.convert_image_format(input_path, output_path, quality, optimize)

def enhance_image(input_path: str, output_path: str, brightness: float = 1.0, contrast: float = 1.0, 
                 saturation: float = 1.0, sharpness: float = 1.0, context: Dict[str, Any] = None) -> ToolResult:
    """Enhance image with brightness, contrast, saturation, and sharpness."""
    return media_processing.enhance_image(input_path, output_path, brightness, contrast, saturation, sharpness)

def apply_image_filter(input_path: str, output_path: str, filter_type: str = "blur", 
                      intensity: float = 1.0, context: Dict[str, Any] = None) -> ToolResult:
    """Apply various filters to images."""
    return media_processing.apply_image_filter(input_path, output_path, filter_type, intensity)

def download_youtube(url: str, output_path: str, quality: str = "best", audio_only: bool = False, 
                    format_preference: str = "mp4", context: Dict[str, Any] = None) -> ToolResult:
    """Download YouTube video with quality options."""
    return media_processing.download_youtube_video(url, output_path, quality, audio_only, format_preference)

def get_media_info(file_path: str, context: Dict[str, Any] = None) -> ToolResult:
    """Get comprehensive media file information."""
    return media_processing.get_media_info(file_path)

# Enhanced tool definitions for registration
ENHANCED_TOOLS = [
    {
        "metadata": ToolMetadata(
            name="resize_image",
            description="Resize image with intelligent aspect ratio preservation and quality control",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "input_path": "string",
                "output_path": "string",
                "width": "integer",
                "height": "integer",
                "maintain_aspect": "boolean",
                "quality": "integer"
            },
            output_schema={
                "input_path": "string",
                "output_path": "string",
                "original_size": "array",
                "new_size": "array",
                "file_size": "integer"
            },
            required_params=["input_path", "output_path"],
            optional_params=["width", "height", "maintain_aspect", "quality", "context"],
            tags=["image", "resize", "scale", "processing"],
            examples=[
                {
                    "input": {"input_path": "photo.jpg", "output_path": "resized.jpg", "width": 800},
                    "output": {"original_size": [1920, 1080], "new_size": [800, 450], "file_size": 102400}
                }
            ],
            security_level="safe"
        ),
        "function": resize_image
    },
    {
        "metadata": ToolMetadata(
            name="convert_image_format",
            description="Convert image between different formats with quality optimization",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "input_path": "string",
                "output_path": "string",
                "quality": "integer",
                "optimize": "boolean"
            },
            output_schema={
                "input_path": "string",
                "output_path": "string",
                "original_format": "string",
                "output_format": "string",
                "compression_ratio": "number"
            },
            required_params=["input_path", "output_path"],
            optional_params=["quality", "optimize", "context"],
            tags=["image", "convert", "format", "compression"],
            examples=[
                {
                    "input": {"input_path": "image.png", "output_path": "image.jpg", "quality": 90},
                    "output": {"original_format": "PNG", "output_format": "JPEG", "compression_ratio": 0.7}
                }
            ],
            security_level="safe"
        ),
        "function": convert_image_format
    },
    {
        "metadata": ToolMetadata(
            name="enhance_image",
            description="Enhance image with brightness, contrast, saturation, and sharpness adjustments",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "input_path": "string",
                "output_path": "string",
                "brightness": "number",
                "contrast": "number",
                "saturation": "number",
                "sharpness": "number"
            },
            output_schema={
                "input_path": "string",
                "output_path": "string",
                "enhancements": "object",
                "enhanced": "boolean"
            },
            required_params=["input_path", "output_path"],
            optional_params=["brightness", "contrast", "saturation", "sharpness", "context"],
            tags=["image", "enhance", "adjust", "improve"],
            examples=[
                {
                    "input": {"input_path": "dark.jpg", "output_path": "bright.jpg", "brightness": 1.3},
                    "output": {"enhancements": {"brightness": 1.3}, "enhanced": True}
                }
            ],
            security_level="safe"
        ),
        "function": enhance_image
    },
    {
        "metadata": ToolMetadata(
            name="apply_image_filter",
            description="Apply various artistic and processing filters to images",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "input_path": "string",
                "output_path": "string",
                "filter_type": "string",
                "intensity": "number"
            },
            output_schema={
                "input_path": "string",
                "output_path": "string",
                "filter_type": "string",
                "intensity": "number"
            },
            required_params=["input_path", "output_path"],
            optional_params=["filter_type", "intensity", "context"],
            tags=["image", "filter", "effect", "artistic"],
            examples=[
                {
                    "input": {"input_path": "photo.jpg", "output_path": "blurred.jpg", "filter_type": "blur", "intensity": 2.0},
                    "output": {"filter_type": "blur", "intensity": 2.0}
                }
            ],
            security_level="safe"
        ),
        "function": apply_image_filter
    },
    {
        "metadata": ToolMetadata(
            name="download_youtube",
            description="Download YouTube videos with quality and format options",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "url": "string",
                "output_path": "string",
                "quality": "string",
                "audio_only": "boolean",
                "format_preference": "string"
            },
            output_schema={
                "url": "string",
                "output_path": "string",
                "video_file": "string",
                "title": "string",
                "duration": "number",
                "file_size": "integer"
            },
            required_params=["url", "output_path"],
            optional_params=["quality", "audio_only", "format_preference", "context"],
            tags=["youtube", "download", "video", "audio"],
            examples=[
                {
                    "input": {"url": "https://youtube.com/watch?v=example", "output_path": "downloads/", "quality": "720p"},
                    "output": {"title": "Example Video", "duration": 300, "file_size": 52428800}
                }
            ],
            security_level="moderate"
        ),
        "function": download_youtube
    },
    {
        "metadata": ToolMetadata(
            name="get_media_info",
            description="Get comprehensive information about media files (images, videos, audio)",
            category=ToolCategory.MEDIA_PROCESSING,
            input_schema={
                "file_path": "string"
            },
            output_schema={
                "file_path": "string",
                "media_type": "string",
                "file_size": "integer",
                "dimensions": "array",
                "duration": "number",
                "format": "string"
            },
            required_params=["file_path"],
            optional_params=["context"],
            tags=["media", "info", "metadata", "analysis"],
            examples=[
                {
                    "input": {"file_path": "video.mp4"},
                    "output": {"media_type": "video", "dimensions": [1920, 1080], "duration": 120.5}
                }
            ],
            security_level="safe"
        ),
        "function": get_media_info
    }
]

