import os
import shutil
from abc import ABC, abstractmethod
from typing import Generator, BinaryIO, Optional
from fastapi import UploadFile
from app.core.config import settings


class StorageService(ABC):
    """Abstract base class defining storage operations for video artifacts."""

    @abstractmethod
    def save(self, file: UploadFile, storage_key: str) -> int:
        """Save an uploaded file and return total bytes written."""
        pass

    @abstractmethod
    def get_stream(self, storage_key: str, start: int = 0, length: Optional[int] = None, chunk_size: int = 1024 * 1024) -> Generator[bytes, None, None]:
        """Stream file bytes chunk-by-chunk for memory-efficient delivery."""
        pass

    @abstractmethod
    def delete(self, storage_key: str) -> bool:
        """Delete file from storage. Return True if deleted, False otherwise."""
        pass

    @abstractmethod
    def exists(self, storage_key: str) -> bool:
        """Check if file exists in storage."""
        pass

    @abstractmethod
    def get_file_size(self, storage_key: str) -> int:
        """Return total size of stored file in bytes."""
        pass


class LocalStorageService(StorageService):
    """
    Local filesystem storage provider for Review-2.
    Saves videos in the configured local directory.
    Designed for seamless future transition to S3StorageService.
    """

    def __init__(self, base_path: Optional[str] = None):
        self.base_path = base_path or settings.STORAGE_PATH
        os.makedirs(self.base_path, exist_ok=True)

    def _get_path(self, storage_key: str) -> str:
        # Sanitize storage_key to prevent directory traversal
        filename = os.path.basename(storage_key)
        return os.path.join(self.base_path, filename)

    def save(self, file: UploadFile, storage_key: str) -> int:
        target_path = self._get_path(storage_key)
        total_size = 0
        chunk_size = 1024 * 1024  # 1MB chunks

        with open(target_path, "wb") as destination:
            while chunk := file.file.read(chunk_size):
                destination.write(chunk)
                total_size += len(chunk)

        file.file.seek(0)
        return total_size

    def get_stream(self, storage_key: str, start: int = 0, length: Optional[int] = None, chunk_size: int = 1024 * 1024) -> Generator[bytes, None, None]:
        target_path = self._get_path(storage_key)
        if not os.path.exists(target_path):
            raise FileNotFoundError(f"Video file {storage_key} not found")

        file_size = os.path.getsize(target_path)
        bytes_to_read = length if length is not None else (file_size - start)

        with open(target_path, "rb") as f:
            f.seek(start)
            bytes_left = bytes_to_read
            while bytes_left > 0:
                current_chunk = min(chunk_size, bytes_left)
                data = f.read(current_chunk)
                if not data:
                    break
                bytes_left -= len(data)
                yield data

    def delete(self, storage_key: str) -> bool:
        target_path = self._get_path(storage_key)
        if os.path.exists(target_path):
            try:
                os.remove(target_path)
                return True
            except OSError:
                return False
        return False

    def exists(self, storage_key: str) -> bool:
        target_path = self._get_path(storage_key)
        return os.path.exists(target_path)

    def get_file_size(self, storage_key: str) -> int:
        target_path = self._get_path(storage_key)
        if not os.path.exists(target_path):
            raise FileNotFoundError(f"Video file {storage_key} not found")
        return os.path.getsize(target_path)


# Default singleton instance
storage_service = LocalStorageService()
