"""
apps/documents/validators.py

Binary file validation helpers for the Documents app.
Validation is signature-based to avoid extension-only checks.
"""

from __future__ import annotations

from zipfile import BadZipFile, ZipFile

from django.conf import settings
from rest_framework import serializers

ALLOWED_SIGNATURE_MIME_TYPES = {
    'application/pdf',
    'image/png',
    'image/jpeg',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
}


def _max_upload_bytes() -> int:
    """
    Resolve maximum upload size in bytes from settings.

    Returns:
        int: Max allowed document size in bytes.
    """
    return int(settings.DOCUMENT_MAX_FILE_SIZE_MB) * 1024 * 1024


def _sniff_mime_type(uploaded_file) -> str | None:
    """
    Detect MIME type from file signature/content.

    Args:
        uploaded_file: Django uploaded file object.

    Returns:
        str | None: Normalized MIME type when recognized; otherwise None.
    """
    original_pos = uploaded_file.tell() if hasattr(uploaded_file, 'tell') else 0
    uploaded_file.seek(0)
    header = uploaded_file.read(16)

    # PDF magic number.
    if header.startswith(b'%PDF-'):
        uploaded_file.seek(original_pos)
        return 'application/pdf'

    # PNG magic number.
    if header.startswith(b'\x89PNG\r\n\x1a\n'):
        uploaded_file.seek(original_pos)
        return 'image/png'

    # JPEG magic number.
    if header.startswith(b'\xff\xd8\xff'):
        uploaded_file.seek(original_pos)
        return 'image/jpeg'

    # DOCX is a ZIP package containing Word-specific members.
    if header.startswith(b'PK\x03\x04'):
        uploaded_file.seek(0)
        try:
            with ZipFile(uploaded_file) as archive:
                names = set(archive.namelist())
                if '[Content_Types].xml' in names and any(name.startswith('word/') for name in names):
                    uploaded_file.seek(original_pos)
                    return 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        except (BadZipFile, ValueError):
            pass

    uploaded_file.seek(original_pos)
    return None


def validate_document_file(uploaded_file) -> str:
    """
    Validate uploaded document against size and signature policy.

    Args:
        uploaded_file: Django uploaded file object.

    Returns:
        str: Normalized detected MIME type.

    Raises:
        serializers.ValidationError: If file exceeds limit or is unsupported.
    """
    if uploaded_file.size > _max_upload_bytes():
        raise serializers.ValidationError(
            f'File exceeds max allowed size of {settings.DOCUMENT_MAX_FILE_SIZE_MB}MB.'
        )

    detected_mime = _sniff_mime_type(uploaded_file)
    allowed_mime_types = set(getattr(settings, 'DOCUMENT_ALLOWED_MIME_TYPES', ALLOWED_SIGNATURE_MIME_TYPES))

    if not detected_mime or detected_mime not in allowed_mime_types:
        raise serializers.ValidationError(
            'Unsupported file type. Allowed types: PDF, PNG, JPG, DOCX.'
        )

    return detected_mime
