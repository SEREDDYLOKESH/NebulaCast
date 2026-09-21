from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class VideoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255, examples=["Demo Video"])


class VideoResponse(VideoBase):
    id: int
    filename: str
    content_type: str
    size: int
    storage_key: str
    owner_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VideoUploadResponse(BaseModel):
    message: str
    video: VideoResponse
