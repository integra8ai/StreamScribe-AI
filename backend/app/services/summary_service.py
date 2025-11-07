"""
Summary service for handling summary-related business logic
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from fastapi import HTTPException
from datetime import datetime
import logging
import requests
import os

from ..models import Summary, SummaryStatus, SummaryType, Stream, DiscordNotification
from ..schemas.summary import (
    SummaryCreate, SummaryResponse, SummaryUpdate, 
    DiscordNotificationRequest, DiscordNotificationResponse
)

logger = logging.getLogger(__name__)

class SummaryService:
    """Service for summary-related operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    async def get_summary(self, stream_id: int) -> SummaryResponse:
        """
        Get summary for a specific stream
        """
        try:
            summary = self.db.query(Summary).filter(
                Summary.stream_id == stream_id
            ).first()
            
            if not summary:
                raise HTTPException(
                    status_code=404,
                    detail=f"Summary for stream {stream_id} not found"
                )
            
            return self._summary_to_response(summary)
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Error getting summary for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to get summary: {str(e)}"
            )
    
    async def create_summary(self, stream_id: int, summary_data: SummaryCreate) -> SummaryResponse:
        """
        Create a new summary for a stream
        """
        try:
            # Verify stream exists
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            # Check if summary already exists
            existing_summary = self.db.query(Summary).filter(
                Summary.stream_id == stream_id
            ).first()
            
            if existing_summary:
                raise HTTPException(
                    status_code=400,
                    detail=f"Summary for stream {stream_id} already exists"
                )
            
            # Create summary
            summary = Summary(
                stream_id=stream_id,
                summary_type=summary_data.summary_type,
                max_length=summary_data.max_length,
                status=SummaryStatus.PENDING
            )
            
            self.db.add(summary)
            self.db.commit()
            self.db.refresh(summary)
            
            # Start background task to generate summary
            await self._generate_summary_background(summary.id, summary_data.custom_prompt)
            
            logger.info(f"Created summary: {summary.id} for stream {stream_id}")
            
            return self._summary_to_response(summary)
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating summary for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to create summary: {str(e)}"
            )
    
    async def update_summary(self, stream_id: int, summary_update: SummaryUpdate) -> SummaryResponse:
        """
        Update a summary
        """
        try:
            summary = self.db.query(Summary).filter(
                Summary.stream_id == stream_id
            ).first()
            
            if not summary:
                raise HTTPException(
                    status_code=404,
                    detail=f"Summary for stream {stream_id} not found"
                )
            
            # Update fields if provided
            update_data = summary_update.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(summary, field, value)
            
            # Recalculate word count if content was updated
            if "content" in update_data and summary.content:
                summary.word_count = len(summary.content.split())
            
            self.db.commit()
            self.db.refresh(summary)
            
            logger.info(f"Updated summary: {summary.id} for stream {stream_id}")
            
            return self._summary_to_response(summary)
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating summary for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to update summary: {str(e)}"
            )
    
    async def send_to_discord(self, stream_id: int, 
                            discord_request: DiscordNotificationRequest = None) -> DiscordNotificationResponse:
        """
        Send summary to Discord
        """
        try:
            if discord_request is None:
                discord_request = DiscordNotificationRequest()
            
            # Get stream and summary
            stream = self.db.query(Stream).filter(Stream.id == stream_id).first()
            if not stream:
                raise HTTPException(
                    status_code=404,
                    detail=f"Stream with ID {stream_id} not found"
                )
            
            summary = self.db.query(Summary).filter(
                Summary.stream_id == stream_id
            ).first()
            
            if not summary or summary.status != SummaryStatus.COMPLETED:
                raise HTTPException(
                    status_code=400,
                    detail="Summary must be completed before sending to Discord"
                )
            
            # Get webhook URL
            webhook_url = discord_request.webhook_url or os.getenv("DISCORD_WEBHOOK_URL")
            if not webhook_url:
                raise HTTPException(
                    status_code=400,
                    detail="Discord webhook URL is required"
                )
            
            # Create Discord message
            message_content = self._format_discord_message(
                stream, summary, discord_request
            )
            
            # Send to Discord
            discord_data = {
                "content": message_content,
                "username": "StreamScribe AI",
                "embeds": self._create_discord_embeds(stream, summary, discord_request)
            }
            
            try:
                response = requests.post(webhook_url, json=discord_data, timeout=10)
                response.raise_for_status()
                
                # Store notification record
                notification = DiscordNotification(
                    stream_id=stream_id,
                    summary_id=summary.id,
                    webhook_url=webhook_url,
                    channel_id=discord_request.channel_id,
                    custom_message=discord_request.custom_message,
                    include_clips=discord_request.include_clips,
                    include_timeline=discord_request.include_timeline,
                    sent=True,
                    sent_at=datetime.utcnow()
                )
                
                self.db.add(notification)
                self.db.commit()
                
                logger.info(f"Sent summary to Discord for stream {stream_id}")
                
                return DiscordNotificationResponse(
                    success=True,
                    webhook_url=webhook_url,
                    sent_at=notification.sent_at
                )
                
            except requests.RequestException as e:
                logger.error(f"Failed to send Discord message: {str(e)}")
                
                # Store failed notification
                notification = DiscordNotification(
                    stream_id=stream_id,
                    summary_id=summary.id,
                    webhook_url=webhook_url,
                    channel_id=discord_request.channel_id,
                    custom_message=discord_request.custom_message,
                    include_clips=discord_request.include_clips,
                    include_timeline=discord_request.include_timeline,
                    sent=False,
                    error_message=str(e)
                )
                
                self.db.add(notification)
                self.db.commit()
                
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to send Discord message: {str(e)}"
                )
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error sending summary to Discord for stream {stream_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Failed to send to Discord: {str(e)}"
            )
    
    async def _generate_summary_background(self, summary_id: int, custom_prompt: Optional[str] = None):
        """
        Background task to generate summary content
        """
        try:
            summary = self.db.query(Summary).filter(Summary.id == summary_id).first()
            if not summary:
                logger.error(f"Summary {summary_id} not found for background generation")
                return
            
            # Update status to processing
            summary.status = SummaryStatus.PROCESSING
            self.db.commit()
            
            # This would be replaced with actual AI summary generation
            # For now, we'll simulate the process
            await self._simulate_summary_generation(summary, custom_prompt)
            
        except Exception as e:
            logger.error(f"Error in background summary generation for {summary_id}: {str(e)}")
            # Update status to failed
            summary = self.db.query(Summary).filter(Summary.id == summary_id).first()
            if summary:
                summary.status = SummaryStatus.FAILED
                summary.error_message = str(e)
                self.db.commit()
    
    async def _simulate_summary_generation(self, summary: Summary, custom_prompt: Optional[str] = None):
        """
        Simulate summary generation (placeholder for AI processing)
        """
        import asyncio
        
        # Simulate AI processing time
        await asyncio.sleep(2)
        
        # Generate simulated content based on summary type
        if summary.summary_type == SummaryType.BRIEF:
            content = f"Brief summary of {summary.stream.title} stream: Key highlights and moments captured. {custom_prompt or 'Generated with AI analysis.'}"
        elif summary.summary_type == SummaryType.KEY_MOMENTS:
            content = f"Key moments from {summary.stream.title}: Epic gaming moments, chat interactions, and skill demonstrations. {custom_prompt or 'AI-identified highlights.'}"
        elif summary.summary_type == SummaryType.HIGHLIGHTS:
            content = f"Highlight reel summary for {summary.stream.title}: Best clips and exciting segments. {custom_prompt or 'Curated highlight moments.'}"
        else:  # DETAILED
            content = f"Detailed analysis of {summary.stream.title}: This stream featured engaging content including gaming highlights, viewer interactions, and impressive moments. The streamer maintained high energy throughout the broadcast. Notable events included epic game moments, community engagement, and skill demonstrations. {custom_prompt or 'Comprehensive AI-generated summary.'}"
        
        # Simulate additional analysis
        topics = ["Gaming", "Entertainment", "Live Stream"]
        key_moments = ["Epic moment", "Chat highlight", "Skill showcase"]
        timeline_events = [
            {
                "timestamp": 123.5,
                "title": "Epic Gaming Moment",
                "description": "Best highlight from the stream"
            }
        ]
        
        # Update summary
        summary.content = content
        summary.topics = topics
        summary.key_moments = key_moments
        summary.timeline_events = timeline_events
        summary.sentiment = "positive"
        summary.status = SummaryStatus.COMPLETED
        summary.word_count = len(content.split())
        
        self.db.commit()
        
        logger.info(f"Summary generation completed: {summary.id}")
    
    def _summary_to_response(self, summary: Summary) -> SummaryResponse:
        """
        Convert Summary model to SummaryResponse
        """
        return SummaryResponse(
            id=summary.id,
            stream_id=summary.stream_id,
            summary_type=summary.summary_type,
            content=summary.content,
            status=summary.status,
            max_length=summary.max_length,
            created_at=summary.created_at,
            updated_at=summary.updated_at,
            timeline_events=summary.timeline_events or [],
            key_moments=summary.key_moments or [],
            topics=summary.topics or [],
            sentiment=summary.sentiment,
            duration=summary.duration,
            word_count=summary.word_count
        )
    
    def _format_discord_message(self, stream: Stream, summary: Summary, 
                              discord_request: DiscordNotificationRequest) -> str:
        """
        Format Discord message content
        """
        message_parts = []
        
        if discord_request.custom_message:
            message_parts.append(discord_request.custom_message)
        
        message_parts.append(f"📺 **{stream.title}** - Stream Summary")
        message_parts.append(f"Platform: {stream.platform.value.title()}")
        message_parts.append(f"Streamer: {stream.streamer_name}")
        
        if summary.content:
            # Truncate if too long for Discord
            content = summary.content
            if len(content) > 1800:  # Discord message limit
                content = content[:1797] + "..."
            message_parts.append(f"\n**Summary:**\n{content}")
        
        return "\n".join(message_parts)
    
    def _create_discord_embeds(self, stream: Stream, summary: Summary, 
                             discord_request: DiscordNotificationRequest) -> List[Dict]:
        """
        Create Discord embeds for rich formatting
        """
        embeds = []
        
        # Main embed
        embed = {
            "title": f"🎮 {stream.title}",
            "description": stream.description or "Stream summary generated by StreamScribe AI",
            "color": 0x7289DA,  # Discord blue
            "fields": []
        }
        
        # Add summary content if available
        if summary.content:
            content = summary.content
            if len(content) > 1000:
                content = content[:997] + "..."
            
            embed["fields"].append({
                "name": "📝 Summary",
                "value": content,
                "inline": False
            })
        
        # Add topics
        if summary.topics:
            embed["fields"].append({
                "name": "🏷️ Topics",
                "value": ", ".join(summary.topics),
                "inline": True
            })
        
        # Add sentiment
        if summary.sentiment:
            sentiment_emoji = {
                "positive": "😊",
                "neutral": "😐", 
                "negative": "😔"
            }.get(summary.sentiment, "🤔")
            
            embed["fields"].append({
                "name": "💭 Sentiment",
                "value": f"{sentiment_emoji} {summary.sentiment.title()}",
                "inline": True
            })
        
        # Add stream info
        embed["fields"].append({
            "name": "📊 Info",
            "value": f"Platform: {stream.platform.value.title()}\nStreamer: {stream.streamer_name}\nClips: Generated",
            "inline": True
        })
        
        embeds.append(embed)
        
        return embeds