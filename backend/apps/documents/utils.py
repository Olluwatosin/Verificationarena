"""
apps/documents/utils.py

Image optimization and metadata extraction utilities for VeriFlow.
"""

import io
from PIL import Image, ExifTags
from django.core.files.uploadedfile import InMemoryUploadedFile


class ImageOptimizer:
    """
    Auto-resizes images (max 1920px width), converts to WebP (80% quality),
    and extracts metadata (GPS, Device Info, Original Size).
    """

    MAX_WIDTH = 1920
    QUALITY = 80
    TARGET_FORMAT = 'WEBP'

    @classmethod
    def optimize(cls, uploaded_file):
        """
        Optimizes an uploaded image file and extracts metadata.
        
        Args:
            uploaded_file: The uploaded file object.
            
        Returns:
            tuple: (optimized_file, metadata_dict, file_type)
        """
        original_name = uploaded_file.name
        original_size = uploaded_file.size
        content_type = uploaded_file.content_type

        # Only optimize images
        if not content_type.startswith('image/'):
            return uploaded_file, {"original_size": original_size}, content_type

        try:
            img = Image.open(uploaded_file)
            metadata = cls._extract_metadata(img, original_size)
            
            # Resize if necessary
            if img.width > cls.MAX_WIDTH:
                ratio = cls.MAX_WIDTH / float(img.width)
                new_height = int(float(img.height) * float(ratio))
                img = img.resize((cls.MAX_WIDTH, new_height), Image.Resampling.LANCZOS)

            # Convert to WebP
            output = io.BytesIO()
            img.save(output, format=cls.TARGET_FORMAT, quality=cls.QUALITY)
            output.seek(0)

            new_name = original_name.rsplit('.', 1)[0] + '.webp'
            optimized_file = InMemoryUploadedFile(
                output,
                'ImageField',
                new_name,
                'image/webp',
                output.getbuffer().nbytes,
                None
            )
            
            return optimized_file, metadata, 'image/webp'
        except Exception as e:
            # If optimization fails, fallback to original
            return uploaded_file, {"original_size": original_size, "optimization_error": str(e)}, content_type

    @classmethod
    def _extract_metadata(cls, img, original_size):
        """Extracts GPS, Device Info and other EXIF data."""
        metadata = {
            "original_size": original_size,
            "device_info": {},
            "gps": {}
        }
        
        try:
            exif = img._getexif()
            if exif:
                for tag, value in exif.items():
                    decoded = ExifTags.TAGS.get(tag, tag)
                    
                    # Device Info
                    if decoded in ['Make', 'Model', 'Software']:
                        metadata["device_info"][decoded] = str(value)
                    
                    # GPS Info
                    if decoded == 'GPSInfo':
                        gps_data = {}
                        for t in value:
                            sub_tag = ExifTags.GPSTAGS.get(t, t)
                            gps_data[sub_tag] = str(value[t])
                        metadata["gps"] = gps_data
        except Exception:
            pass # EXIF extraction is best-effort
            
        return metadata
