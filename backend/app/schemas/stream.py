"""
Stream-related Pydantic schemas for StreamScribe AI
"""
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, Literal, Dict, Any
from datetime import datetime
from enum import Enum

class StreamStatus(str, Enum):
    """Stream processing status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

class StreamPlatform(str, Enum):
    """Supported streaming platforms"""
    TWITCH = "twitch"
    YOUTUBE = "youtube"

class StreamCreate(BaseModel):
    """Schema for creating a new stream"""
    title: str = Field(..., min_length=1, max_length=255, description="Stream title")
    description: Optional[str] = Field(None, max_length=1000, description="Stream description")
    platform: StreamPlatform = Field(..., description="Streaming platform (twitch or youtube)")
    url: HttpUrl = Field(..., description="Stream URL")
    streamer_name: str = Field(..., min_length=1, max_length=100, description="Streamer/Channel name")
    duration_minutes: Optional[int] = Field(None, gt=0, description="Expected duration in minutes")
    max_clips: Optional[int] = Field(5, ge=1, le=50, description="Maximum number of clips to generate")
    clip_duration: Optional[int] = Field(30, ge=15, le=45, description="Clip duration in seconds")
    settings: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Additional processing settings")
    
    class Config:
        schema_extra = {
            "example": {
                "title": "Epic Gaming Stream Highlights",
                "description": "Amazing gaming moments and highlights",
                "platform": "twitch",
                "url": "https://twitch.tv/some_streamer",
                "streamer_name": "SomeStreamer",
                "duration_minutes": 120,
                "max_clips": 10,
                "clip_duration": 30,
                "settings": {
                    "enable_transcription": True,
                    "enable_emotion_detection": True,
                    "enable_scene_detection": True
                }
            }
        }

class StreamResponse(BaseModel):
    """Schema for stream response data"""
    id: int = Field(..., description="Unique stream identifier")
    title: str = Field(..., description="Stream title")
    description: Optional[str] = Field(None, description="Stream description")
    platform: StreamPlatform = Field(..., description="Streaming platform")
    url: str = Field(..., description="Stream URL")
    streamer_name: str = Field(..., description="Streamer/Channel name")
    status: StreamStatus = Field(..., description="Current processing status")
    duration_minutes: Optional[int] = Field(None, description="Expected duration in minutes")
    max_clips: int = Field(5, description="Maximum number of clips to generate")
    clip_duration: int = Field(30, description="Clip duration in seconds")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    started_at: Optional[datetime] = Field(None, description="Processing start time")
    completed_at: Optional[datetime] = Field(None, description="Processing completion time")
    error_message: Optional[str] = Field(None, description="Error message if processing failed")
    settings: Dict[str, Any] = Field(default_factory=dict, description="Processing settings")
    
    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "title": "Epic Gaming Stream Highlights",
                "description": "Amazing gaming moments and highlights",
                "platform": "twitch",
                "url": "https://twitch.tv/some_streamer",
                "streamer_name": "SomeStreamer",
                "status": "processing",
                "duration_minutes": 120,
                "max_clips": 10,
                "clip_duration": 30,
                "created_at": "2023-11-07T18:30:00Z",
                "updated_at": "2023-11-07T18:35:00Z",
                "started_at": "2023-11-07T18:31:00Z",
                "completed_at": None,
                "error_message": None,
                "settings": {
                    "enable_transcription": True,
                    "enable_emotion_detection": True,
                    "enable_scene_detection": True
                }
            }
        }

class StreamUpdate(BaseModel):
    """Schema for updating stream data"""
    title: Optional[str] = Field(None, min_length=1, max_length=255, description="Stream title")
    description: Optional[str] = Field(None, max_length=1000, description="Stream description")
    status: Optional[StreamStatus] = Field(None, description="Processing status")
    duration_minutes: Optional[int] = Field(None, gt=0, description="Expected duration in minutes")
    max_clips: Optional[int] = Field(None, ge=1, le=50, description="Maximum number of clips to generate")
    clip_duration: Optional[int] = Field(None, ge=15, le=45, description="Clip duration in seconds")
    settings: Optional[Dict[str, Any]] = Field(None, description="Processing settings")