import os
import uuid
import aiofiles
from pathlib import Path
from typing import Optional
from fastapi import UploadFile, HTTPException, status

from app.config import settings
from app.models import MessageType


class FileManager:
    """Handle file uploads and secure URL generation."""

    def __init__(self):
        self.upload_dir = Path(settings.UPLOAD_DIR)
        self._ensure_upload_directories()

    def _ensure_upload_directories(self):
        """Create upload directories if they don't exist."""
        directories = ["images", "videos", "audio", "documents"]
        for directory in directories:
            (self.upload_dir / directory).mkdir(parents=True, exist_ok=True)

    def _get_file_extension(self, filename: str) -> str:
        """Extract file extension."""
        return filename.rsplit(".", 1)[1].lower() if "." in filename else ""

    def _validate_file(self, file: UploadFile) -> MessageType:
        """Validate file type and return message type."""
        extension = self._get_file_extension(file.filename)

        if extension not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File type .{extension} not allowed"
            )

        # Determine message type based on extension
        if extension in {"jpg", "jpeg", "png", "gif"}:
            return MessageType.IMAGE
        elif extension in {"mp4", "mov", "avi"}:
            return MessageType.VIDEO
        elif extension in {"mp3", "wav", "ogg"}:
            return MessageType.AUDIO
        elif extension in {"pdf", "docx", "txt", "doc"}:
            return MessageType.DOCUMENT
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unknown file type"
            )

    def _get_subdirectory(self, message_type: MessageType) -> str:
        """Get subdirectory based on message type."""
        mapping = {
            MessageType.IMAGE: "images",
            MessageType.VIDEO: "videos",
            MessageType.AUDIO: "audio",
            MessageType.DOCUMENT: "documents",
        }
        return mapping.get(message_type, "documents")

    async def save_file(self, file: UploadFile) -> tuple:
        """
        Save uploaded file and return (file_url, message_type, file_size).

        Args:
            file: The uploaded file

        Returns:
            tuple: (file_url, message_type, file_size in bytes)
        """
        # Validate file
        message_type = self._validate_file(file)

        # Generate unique filename
        extension = self._get_file_extension(file.filename)
        unique_filename = f"{uuid.uuid4()}.{extension}"
        subdirectory = self._get_subdirectory(message_type)

        # Full file path
        file_path = self.upload_dir / subdirectory / unique_filename

        # Save file asynchronously
        file_size = 0
        try:
            async with aiofiles.open(file_path, "wb") as f:
                content = await file.read()
                file_size = len(content)

                # Check file size
                if file_size > settings.MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"File size exceeds maximum allowed size of {settings.MAX_FILE_SIZE} bytes"
                    )

                await f.write(content)
        except Exception as e:
            if file_path.exists():
                os.remove(file_path)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to save file: {str(e)}"
            )

        # Generate secure URL (relative path)
        file_url = f"/uploads/{subdirectory}/{unique_filename}"

        return file_url, message_type, file_size

    def delete_file(self, file_url: str) -> bool:
        """Delete a file given its URL."""
        try:
            # Extract path from URL
            file_path = self.upload_dir / file_url.replace("/uploads/", "")
            if file_path.exists():
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False


# Global file manager instance
file_manager = FileManager()
