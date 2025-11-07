"""
Clip-related Pydantic schemas for StreamScribe AI
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

class ClipStatus(str, Enum):
    """Clip processing status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    EXPORTED = "exported"

class ClipCreate(BaseModel):
    """Schema for creating a new clip"""
    stream_id: int = Field(..., gt=0, description="Associated stream ID")
    start_time: float = Field(..., ge=0, description="Start time in seconds")
    end_time: float = Field(..., gt=0, description="End time in seconds")
    title: Optional[str] = Field(None, max_length=255, description="Clip title")
    description: Optional[str] = Field(None, max_length=1000, description="Clip description")
    score: Optional[float] = Field(None, ge=0, le=100, description="Highlight score (0-100)")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional clip metadata")
    
    class Config:
        schema_extra = {
            "example": {
                "stream_id": 1,
                "start_time": 123.5,
                "end_time": 156.8,
                "title": "Epic Gaming Moment",
                "description": "Best gaming highlight from the stream",
                "score": 85.5,
                "metadata": {
                    "emotion_score": 0.8,
                    "scene_change_detected": True,
                    "chat_engagement": 0.9
                }
            }
        }

class ClipResponse(BaseModel):
    """Schema for clip response data"""
    id: int = Field(..., description="Unique clip identifier")
    stream_id: int = Field(..., description="Associated stream ID")
    start_time: float = Field(..., description="Start time in seconds")
    end_time: float = Field(..., description="End time in seconds")
    duration: float = Field(..., description="Clip duration in seconds")
    title: Optional[str] = Field(None, description="Clip title")
    description: Optional[str] = Field(None, description="Clip description")
    status: ClipStatus = Field(..., description="Clip processing status")
    score: Optional[float] = Field(None, description="Highlight score (0-100)")
    video_path: Optional[str] = Field(None, description="Path to generated video file")
    thumbnail_path: Optional[str] = Field(None, description="Path to thumbnail image")
    transcript: Optional[str] = Field(None, description="Clip transcript text")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "stream_id": 1,
                "start_time": 123.5,
                "end_time": 156.8,
                "duration": 33.3,
                "title": "Epic Gaming Moment",
                "description": "Best gaming highlight from the stream",
                "status": "completed",
                "score": 85.5,
                "video_path": "/storage/clips/clip_1.mp4",
                "thumbnail_path": "/storage/clips/clip_1_thumb.jpg",
                "transcript": "This is an amazing moment where the streamer...",
                "created_at": "2023-11-07T18:30:00Z",
                "updated_at": "2023-11-07T18:35:00Z",
                "metadata": {
                    "emotion_score": 0.8,
                    "scene_change_detected": True,
                    "chat_engagement": 0.9,
                    "audio_excitement": 0.75
                }
            }
        }

class ClipUpdate(BaseModel):
    """Schema for updating clip data"""
    title: Optional[str] = Field(None, max_length=255, description="Clip title")
    description: Optional[str] = Field(None, max_length=1000, description="Clip description")
    score: Optional[float] = Field(None, ge=0, le=100, description="Highlight score (0-100)")
    status: Optional[ClipStatus] = Field(None, description="Clip processing status")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")

class ClipListResponse(BaseModel):
    """Schema for listing clips with pagination"""
    clips: List[ClipResponse] = Field(..., description="List of clips")
    total: int = Field(..., description="Total number of clips")
    page: int = Field(..., description="Current page number")
    per_page: int = Field(..., description="Number of clips per page")
    has_next: bool = Field(..., description="Whether there are more clips")
    has_prev: bool = Field(..., description="Whether there are previous clips")
    
    class Config:
        schema_extra = {
            "example": {
                "clips": [],
                "total": 5,
                "page": 1,
                "per_page": 10,
                "has_next": False,
                "has_prev": False
            }
        }

class ClipExportRequest(BaseModel):
    """Schema for clip export request"""
    include_transcript: bool = Field(True, description="Include transcript in export")
    include_subtitles: bool = Field(True, description="Include subtitle file")
    quality: Optional[str] = Field("1080p", description="Video quality")
    format: Optional[str] = Field("mp4", description="Export format")
    
    class Config:
        schema_extra = {
            "example": {
                "include_transcript": True,
                "include_subtitles": True,
                "quality": "1080p",
                "format": "mp4"
            }
        }