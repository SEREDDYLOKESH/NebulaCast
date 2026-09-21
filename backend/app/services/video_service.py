import os
import uuid
from typing import List, Optional, Tuple
from fastapi import UploadFile, HTTPException, status
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User
from app.models.video import Video
from app.services.storage_service import storage_service


class VideoService:
    @staticmethod
    def upload_video(
        db: Session,
        user: User,
        title: str,
        file: UploadFile
    ) -> Video:
        """Validate, store video file locally, and record metadata in PostgreSQL."""
        # Validate filename
        if not file.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No filename provided"
            )

        # Validate file extension
        _, ext = os.path.splitext(file.filename.lower())
        if ext not in settings.ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported video format: {ext}. Allowed formats: {', '.join(settings.ALLOWED_EXTENSIONS)}"
            )

        # Generate unique storage key (uuid + extension)
        unique_storage_key = f"{uuid.uuid4().hex}{ext}"

        # Stream save to disk using storage abstraction
        try:
            bytes_written = storage_service.save(file, unique_storage_key)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to write video file to storage: {str(e)}"
            )

        # Validate max size
        max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
        if bytes_written > max_bytes:
            storage_service.delete(unique_storage_key)
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB}MB"
            )

        # Determine content type
        content_type = file.content_type or f"video/{ext.lstrip('.')}"

        # Record metadata in PostgreSQL
        video = Video(
            title=title.strip() or file.filename,
            filename=file.filename,
            content_type=content_type,
            size=bytes_written,
            storage_key=unique_storage_key,
            owner_id=user.id
        )
        db.add(video)
        db.commit()
        db.refresh(video)
        return video

    @staticmethod
    def list_user_videos(db: Session, user: User) -> List[Video]:
        """List all videos belonging to the authenticated user."""
        return db.query(Video).filter(Video.owner_id == user.id).order_by(Video.created_at.desc()).all()

    @staticmethod
    def get_video_by_id(db: Session, video_id: int, user: User) -> Video:
        """Retrieve video by ID and verify existence and authorization."""
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )
        return video

    @staticmethod
    def delete_video(db: Session, video_id: int, user: User) -> bool:
        """Delete physical video file and remove database metadata. Only owner can delete."""
        video = db.query(Video).filter(Video.id == video_id).first()
        if not video:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Video not found"
            )

        if video.owner_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to delete this video"
            )

        # Delete physical file
        storage_service.delete(video.storage_key)

        # Delete database record
        db.delete(video)
        db.commit()
        return True

    @staticmethod
    def parse_range_header(range_header: Optional[str], file_size: int) -> Tuple[int, int, int]:
        """
        Parse HTTP Range header (e.g. 'bytes=0-1048575' or 'bytes=5000-').
        Returns (start_byte, end_byte, content_length).
        """
        if not range_header or not range_header.startswith("bytes="):
            return 0, file_size - 1, file_size

        try:
            byte_range = range_header.replace("bytes=", "").strip()
            parts = byte_range.split("-")
            start = int(parts[0]) if parts[0] else 0
            end = int(parts[1]) if len(parts) > 1 and parts[1] else file_size - 1

            # Validate range bounds
            if start >= file_size:
                raise HTTPException(
                    status_code=status.HTTP_416_REQUESTED_RANGE_NOT_SATISFIABLE,
                    detail="Requested Range Not Satisfiable",
                    headers={"Content-Range": f"bytes */{file_size}"}
                )

            end = min(end, file_size - 1)
            content_length = (end - start) + 1
            return start, end, content_length
        except (ValueError, IndexError):
            return 0, file_size - 1, file_size
