from typing import List, Optional
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, Request, Response, status
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.database.database import get_db
from app.models.user import User
from app.schemas.video import VideoResponse, VideoUploadResponse
from app.services.video_service import VideoService
from app.services.storage_service import storage_service
from app.dependencies.auth import get_current_user, get_current_user_flexible

router = APIRouter(prefix="/videos", tags=["Videos"])


@router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_video(
    title: str = Form(...),
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a video file (multipart/form-data).
    - Accepts: .mp4, .webm, .mov
    - Generates unique storage key
    - Writes file stream chunk-by-chunk to storage
    - Records metadata in PostgreSQL
    """
    video = VideoService.upload_video(
        db=db,
        user=current_user,
        title=title,
        file=file
    )
    return {
        "message": "Video uploaded successfully",
        "video": video
    }


@router.get("", response_model=List[VideoResponse])
@router.get("/", response_model=List[VideoResponse])
def list_videos(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all videos belonging to current authenticated user."""
    return VideoService.list_user_videos(db=db, user=current_user)


@router.get("/{video_id}", response_model=VideoResponse)
def get_video_metadata(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Retrieve metadata of a specific video."""
    return VideoService.get_video_by_id(db=db, video_id=video_id, user=current_user)


@router.get("/{video_id}/stream")
def stream_video(
    video_id: int,
    request: Request,
    current_user: User = Depends(get_current_user_flexible),
    db: Session = Depends(get_db)
):
    """
    Stream video chunk-by-chunk with HTTP Range Requests support (RFC 7233).
    - Accepts JWT via Bearer Authorization header OR ?token=<jwt> query parameter.
    - Supports fast seeking/scrubbing in HTML5 video players.
    - Returns HTTP 206 Partial Content when Range header is provided.
    - Avoids loading entire video into memory.
    """
    video = VideoService.get_video_by_id(db=db, video_id=video_id, user=current_user)
    
    if not storage_service.exists(video.storage_key):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Video file missing from storage"
        )

    file_size = storage_service.get_file_size(video.storage_key)
    range_header = request.headers.get("Range") or request.headers.get("range")

    if range_header:
        start, end, content_length = VideoService.parse_range_header(range_header, file_size)
        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(content_length),
            "Content-Type": video.content_type,
        }
        stream_generator = storage_service.get_stream(video.storage_key, start=start, length=content_length)
        return StreamingResponse(
            stream_generator,
            status_code=status.HTTP_206_PARTIAL_CONTENT,
            headers=headers
        )
    else:
        headers = {
            "Accept-Ranges": "bytes",
            "Content-Length": str(file_size),
            "Content-Type": video.content_type,
        }
        stream_generator = storage_service.get_stream(video.storage_key, start=0, length=file_size)
        return StreamingResponse(
            stream_generator,
            status_code=status.HTTP_200_OK,
            headers=headers
        )


@router.delete("/{video_id}")
def delete_video(
    video_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a video.
    - Verifies ownership (only owner can delete)
    - Deletes physical video file from storage
    - Deletes metadata from PostgreSQL
    """
    VideoService.delete_video(db=db, video_id=video_id, user=current_user)
    return {"message": "Video successfully deleted", "video_id": video_id}
