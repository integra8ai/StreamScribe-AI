"""
Summary-related Pydantic schemas for StreamScribe AI
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from enum import Enum

class SummaryStatus(str, Enum):
    """Summary generation status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class SummaryType(str, Enum):
    """Type of summary"""
    DETAILED = "detailed"
    BRIEF = "brief"
    KEY_MOMENTS = "key_moments"
    HIGHLIGHTS = "highlights"

class TimelineEvent(BaseModel):
    """Schema for timeline events in summary"""
    timestamp: float = Field(..., description="Event timestamp in seconds")
    title: str = Field(..., max_length=255, description="Event title")
    description: str = Field(..., description="Event description")
    clip_id: Optional[int] = Field(None, description="Associated clip ID")
    
    class Config:
        schema_extra = {
            "example": {
                "timestamp": 123.5,
                "title": "Epic Gaming Moment",
                "description": "Best highlight from the stream",
                "clip_id": 1
            }
        }

class SummaryCreate(BaseModel):
    """Schema for creating a summary"""
    stream_id: int = Field(..., gt=0, description="Associated stream ID")
    summary_type: SummaryType = Field(SummaryType.DETAILED, description="Type of summary to generate")
    max_length: Optional[int] = Field(500, ge=100, le=2000, description="Maximum summary length in characters")
    include_timeline: bool = Field(True, description="Include timeline events")
    custom_prompt: Optional[str] = Field(None, max_length=500, description="Custom prompt for summary generation")
    
    class Config:
        schema_extra = {
            "example": {
                "stream_id": 1,
                "summary_type": "detailed",
                "max_length": 800,
                "include_timeline": True,
                "custom_prompt": "Focus on the most exciting gaming moments"
            }
        }

class SummaryResponse(BaseModel):
    """Schema for summary response data"""
    id: int = Field(..., description="Unique summary identifier")
    stream_id: int = Field(..., description="Associated stream ID")
    summary_type: SummaryType = Field(..., description="Type of summary")
    content: str = Field(..., description="Summary content")
    status: SummaryStatus = Field(..., description="Summary generation status")
    max_length: int = Field(..., description="Maximum summary length")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    timeline_events: List[TimelineEvent] = Field(default_factory=list, description="Timeline events")
    key_moments: List[str] = Field(default_factory=list, description="Key moments from the stream")
    topics: List[str] = Field(default_factory=list, description="Main topics covered")
    sentiment: Optional[str] = Field(None, description="Overall sentiment analysis")
    duration: Optional[float] = Field(None, description="Stream duration in seconds")
    word_count: int = Field(..., description="Number of words in summary")
    
    class Config:
        schema_extra = {
            "example": {
                "id": 1,
                "stream_id": 1,
                "summary_type": "detailed",
                "content": "This stream featured exciting gaming moments including an epic boss fight, hilarious chat interactions, and impressive skill demonstrations. The streamer maintained high energy throughout, engaging with viewers and showcasing various game mechanics. Notable highlights include...",
                "status": "completed",
                "max_length": 800,
                "created_at": "2023-11-07T18:30:00Z",
                "updated_at": "2023-11-07T18:35:00Z",
                "timeline_events": [
                    {
                        "timestamp": 123.5,
                        "title": "Epic Gaming Moment",
                        "description": "Best highlight from the stream",
                        "clip_id": 1
                    }
                ],
                "key_moments": [
                    "Epic boss fight",
                    "Hilarious chat interaction",
                    "Impressive skill demonstration"
                ],
                "topics": [
                    "Gaming",
                    "Entertainment",
                    "Skill demonstration"
                ],
                "sentiment": "positive",
                "duration": 7200.0,
                "word_count": 85
            }
        }

class SummaryUpdate(BaseModel):
    """Schema for updating summary data"""
    content: Optional[str] = Field(None, description="Summary content")
    status: Optional[SummaryStatus] = Field(None, description="Summary status")
    custom_prompt: Optional[str] = Field(None, max_length=500, description="Custom prompt for regeneration")
    timeline_events: Optional[List[TimelineEvent]] = Field(None, description="Timeline events")
    key_moments: Optional[List[str]] = Field(None, description="Key moments")
    topics: Optional[List[str]] = Field(None, description="Main topics")
    sentiment: Optional[str] = Field(None, description="Overall sentiment")

class DiscordNotificationRequest(BaseModel):
    """Schema for Discord notification request"""
    channel_id: Optional[str] = Field(None, description="Discord channel ID")
    webhook_url: Optional[str] = Field(None, description="Discord webhook URL")
    include_clips: bool = Field(True, description="Include clip links")
    include_timeline: bool = Field(True, description="Include timeline events")
    custom_message: Optional[str] = Field(None, max_length=2000, description="Custom message to include")
    
    class Config:
        schema_extra = {
            "example": {
                "channel_id": "123456789",
                "include_clips": True,
                "include_timeline": True,
                "custom_message": "Check out these amazing highlights!"
            }
        }

class DiscordNotificationResponse(BaseModel):
    """Schema for Discord notification response"""
    success: bool = Field(..., description="Whether notification was successful")
    message_id: Optional[str] = Field(None, description="Discord message ID")
    webhook_url: Optional[str] = Field(None, description="Webhook URL used")
    error_message: Optional[str] = Field(None, description="Error message if failed")
    sent_at: datetime = Field(..., description="When notification was sent")
    
    class Config:
        schema_extra = {
            "example": {
                "success": True,
                "message_id": "987654321",
                "webhook_url": "https://discord.com/api/webhooks/...",
                "error_message": None,
                "sent_at": "2023-11-07T18:35:00Z"
            }
        }