"""
Media Processing Service for image and video processing..
"""

import os
import uuid
from typing import List, Optional, TYPE_CHECKING
from fastapi import UploadFile
from google.cloud import storage
import io
from app.config import bucket, GCS_BUCKET

if TYPE_CHECKING:
    from PIL import Image

# Conditional import for PIL
try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    print("⚠️ PIL (Pillow) not available - image processing features will be limited")
    print("Install with: pip install Pillow")

class MediaProcessorService:
    def __init__(self):
        # Use the configured storage client and bucket from config
        self.storage_client = storage.Client()
        self.bucket = bucket
    
    async def process_media(self, file_url: str, operations: List[str], output_format: Optional[str] = None) -> str:
        """
        Process media files with various operations
        """
        try:
            # Download the file from URL
            file_data = await self._download_file(file_url)
            
            # Determine file type and process accordingly
            if self._is_image_file(file_url):
                processed_data = await self._process_image_data(file_data, operations, output_format)
            elif self._is_video_file(file_url):
                processed_data = await self._process_video_data(file_data, operations, output_format)
            else:
                raise ValueError("Unsupported file type")
            
            # Upload processed file
            file_id = str(uuid.uuid4())
            processed_url = await self._upload_processed_file(processed_data, file_id, output_format)
            
            return processed_url
            
        except Exception as e:
            print(f"Error processing media: {e}")
            raise
    
    async def upload_file(self, file: UploadFile, file_id: str) -> str:
        """
        Upload a file to cloud storage
        """
        try:
            file_content = await file.read()
            
            # Determine file type and path
            file_type = self._get_file_type(file.content_type)
            filename = f"{file_type}/{file_id}/{file.filename}"
            
            blob = self.bucket.blob(filename)
            blob.upload_from_string(
                file_content,
                content_type=file.content_type
            )
            
            return f"https://storage.googleapis.com/{self.bucket.name}/{filename}"
            
        except Exception as e:
            print(f"Error uploading file: {e}")
            raise
    
    async def process_image(self, file: UploadFile, file_id: str, operations: List[str]) -> str:
        """
        Process an uploaded image with specific operations
        """
        try:
            file_content = await file.read()
            processed_data = await self._process_image_data(file_content, operations)
            
            # Upload processed image
            processed_url = await self._upload_processed_file(processed_data, file_id, "image")
            
            return processed_url
            
        except Exception as e:
            print(f"Error processing image: {e}")
            raise
    
    async def process_video(self, file: UploadFile, file_id: str, operations: List[str]) -> str:
        """
        Process an uploaded video with specific operations
        """
        try:
            file_content = await file.read()
            processed_data = await self._process_video_data(file_content, operations)
            
            # Upload processed video
            processed_url = await self._upload_processed_file(processed_data, file_id, "video")
            
            return processed_url
            
        except Exception as e:
            print(f"Error processing video: {e}")
            raise
    
    async def delete_file(self, file_id: str) -> bool:
        """
        Delete a processed file
        """
        try:
            # Find the file in storage
            blobs = self.bucket.list_blobs(prefix=f"processed/")
            for blob in blobs:
                if file_id in blob.name:
                    blob.delete()
                    return True
            
            return False
            
        except Exception as e:
            print(f"Error deleting file: {e}")
            return False
    
    async def _process_image_data(self, image_data: bytes, operations: List[str], output_format: Optional[str] = None) -> bytes:
        """
        Process image data with specified operations
        """
        if not PIL_AVAILABLE:
            print("⚠️ PIL not available - returning original image data")
            return image_data
            
        try:
            # Open image
            image = Image.open(io.BytesIO(image_data))
            
            # Apply operations
            for operation in operations:
                if operation == "resize":
                    image = await self._resize_image(image)
                elif operation == "compress":
                    image = await self._compress_image(image)
                elif operation == "watermark":
                    image = await self._add_watermark(image)
                elif operation == "grayscale":
                    image = image.convert('L')
                elif operation == "blur":
                    from PIL import ImageFilter
                    image = image.filter(ImageFilter.BLUR)
                elif operation == "sharpen":
                    from PIL import ImageEnhance
                    enhancer = ImageEnhance.Sharpness(image)
                    image = enhancer.enhance(2.0)
            
            # Convert to bytes
            output_buffer = io.BytesIO()
            
            # Determine output format
            if output_format:
                format_map = {
                    "jpeg": "JPEG",
                    "jpg": "JPEG", 
                    "png": "PNG",
                    "webp": "WEBP"
                }
                save_format = format_map.get(output_format.lower(), "JPEG")
            else:
                save_format = "JPEG"
            
            # Save with quality settings
            if save_format == "JPEG":
                image.save(output_buffer, format=save_format, quality=85, optimize=True)
            else:
                image.save(output_buffer, format=save_format, optimize=True)
            
            return output_buffer.getvalue()
            
        except Exception as e:
            print(f"Error processing image data: {e}")
            raise
    
    async def _process_video_data(self, video_data: bytes, operations: List[str], output_format: Optional[str] = None) -> bytes:
        """
        Process video data with specified operations
        Note: This is a placeholder - actual video processing would require ffmpeg or similar
        """
        try:
            # For now, return original data
            # In a real implementation, you would use ffmpeg-python or similar
            print("Video processing not yet implemented - returning original data")
            return video_data
            
        except Exception as e:
            print(f"Error processing video data: {e}")
            raise
    
    async def _resize_image(self, image) -> 'Image.Image':
        """
        Resize image to standard dimensions
        """
        if not PIL_AVAILABLE:
            return image
            
        # Standard sizes for web
        max_width = 1200
        max_height = 800
        
        # Calculate new dimensions
        width, height = image.size
        if width > max_width or height > max_height:
            ratio = min(max_width / width, max_height / height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        return image
    
    async def _compress_image(self, image) -> 'Image.Image':
        """
        Compress image by reducing quality
        """
        # This is handled in the save operation with quality parameter
        return image
    
    async def _add_watermark(self, image) -> 'Image.Image':
        """
        Add a simple watermark to the image
        """
        if not PIL_AVAILABLE:
            return image
            
        try:
            # Create a simple text watermark
            from PIL import ImageDraw, ImageFont
            
            # Create a copy of the image
            watermarked = image.copy()
            draw = ImageDraw.Draw(watermarked)
            
            # Try to use a default font, fallback to default if not available
            try:
                font = ImageFont.truetype("arial.ttf", 24)
            except:
                font = ImageFont.load_default()
            
            # Add watermark text
            text = "Content House"
            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]
            
            # Position watermark in bottom right
            x = image.width - text_width - 20
            y = image.height - text_height - 20
            
            # Draw semi-transparent background
            draw.rectangle([x-5, y-5, x+text_width+5, y+text_height+5], fill=(0, 0, 0, 128))
            
            # Draw text
            draw.text((x, y), text, fill=(255, 255, 255, 200), font=font)
            
            return watermarked
            
        except Exception as e:
            print(f"Error adding watermark: {e}")
            return image
    
    async def _download_file(self, file_url: str) -> bytes:
        """
        Download file from URL
        """
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(file_url) as response:
                    return await response.read()
        except Exception as e:
            print(f"Error downloading file: {e}")
            raise
    
    async def _upload_processed_file(self, file_data: bytes, file_id: str, file_type: str) -> str:
        """
        Upload processed file to cloud storage
        """
        try:
            filename = f"processed/{file_type}/{file_id}.{self._get_extension(file_type)}"
            blob = self.bucket.blob(filename)
            
            content_type = self._get_content_type(file_type)
            blob.upload_from_string(
                file_data,
                content_type=content_type
            )
            
            return f"https://storage.googleapis.com/{self.bucket.name}/{filename}"
            
        except Exception as e:
            print(f"Error uploading processed file: {e}")
            raise
    
    def _is_image_file(self, file_url: str) -> bool:
        """Check if file is an image"""
        image_extensions = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']
        return any(ext in file_url.lower() for ext in image_extensions)
    
    def _is_video_file(self, file_url: str) -> bool:
        """Check if file is a video"""
        video_extensions = ['.mp4', '.avi', '.mov', '.wmv', '.flv', '.webm']
        return any(ext in file_url.lower() for ext in video_extensions)
    
    def _get_file_type(self, content_type: str) -> str:
        """Get file type from content type"""
        if content_type.startswith('image/'):
            return 'images'
        elif content_type.startswith('video/'):
            return 'videos'
        else:
            return 'files'
    
    def _get_extension(self, file_type: str) -> str:
        """Get file extension for file type"""
        extensions = {
            'image': 'jpg',
            'video': 'mp4',
            'audio': 'mp3'
        }
        return extensions.get(file_type, 'bin')
    
    def _get_content_type(self, file_type: str) -> str:
        """Get content type for file type"""
        content_types = {
            'image': 'image/jpeg',
            'video': 'video/mp4',
            'audio': 'audio/mpeg'
        }
        return content_types.get(file_type, 'application/octet-stream')

# Create service instance
media_processor_service = MediaProcessorService() 